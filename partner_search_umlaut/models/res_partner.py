# Copyright 2023 Camptocamp SA
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import api, fields, models
from odoo.fields import Domain

from ..libs.umlaut import NON_UMLAUT_RE, UMLAUT_RE, remove_umlaut, replace_with_umlaut


class ResPartner(models.Model):
    _inherit = "res.partner"

    smart_search = fields.Char(
        compute="_compute_smart_search",
        search="_search_smart_search",
        help="Search names in any word order, including German umlaut spellings.",
    )

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        super_res = super().name_search(name, domain, operator=operator, limit=limit)
        if name and operator in ("like", "ilike"):
            base_domain = list(domain or [])
            if operator in ("ilike", "like"):
                domain = [("display_name", operator, name.replace(" ", "%"))]
                super_res = _extend_name_results(
                    self, base_domain + domain, super_res, limit
                )
            if len(super_res) < limit:
                word_domain = build_name_search_domain(operator, name)
                domain = base_domain + word_domain
                super_res = _extend_name_results(self, domain, super_res, limit)
        return super_res

    def _compute_smart_search(self):
        self.update({"smart_search": False})

    @api.model
    def _search_smart_search(self, operator, value):
        name = value
        if name and operator in ("like", "ilike"):
            word_domain = build_name_search_domain(operator, value)
            return Domain(word_domain)
        return Domain.TRUE


def _extend_name_results(self, domain, results, limit):
    result_count = len(results)
    if result_count < limit:
        domain += [("id", "not in", [x[0] for x in results])]
        recs = self.search(domain, limit=limit - result_count)
        results.extend((rec.id, rec.display_name) for rec in recs)
    return results


def build_name_search_domain(operator, name):
    """Look for display name matching all the words in the argument, but in any
    order and taking into account umlauts on a/o/u which could be spelled as
    ae/oe/ue"""
    assert operator in ("like", "ilike")
    if UMLAUT_RE.search(name):
        alternate_name = remove_umlaut(name)
    elif NON_UMLAUT_RE.search(name):
        alternate_name = replace_with_umlaut(name)
    else:
        return [("display_name", operator, word) for word in name.split()]

    word_domain = []
    for word, alternate_word in zip(name.split(), alternate_name.split(), strict=False):
        if word_domain:
            word_domain.insert(0, "&")
        if word != alternate_word:
            word_domain += [
                "|",
                ("display_name", operator, word),
                ("display_name", operator, alternate_word),
            ]
        else:
            word_domain.append(("display_name", operator, word))
    return word_domain
