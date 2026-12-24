# Copyright 2023 Camptocamp SA
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl)
from odoo.addons.base.tests.common import BaseCommon


class TestUmlautSearch(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        partner_ae = cls._create_partner("Maeller")
        partner_ae_umlaut = cls._create_partner("Mäller")
        cls.ae_partners = partner_ae | partner_ae_umlaut
        partner_ue = cls._create_partner("Mueller")
        partner_ue_umlaut = cls._create_partner("Müller")
        cls.ue_partners = partner_ue | partner_ue_umlaut
        partner_oe = cls._create_partner("Moeller")
        partner_oe_umlaut = cls._create_partner("Möller")
        cls.oe_partners = partner_oe | partner_oe_umlaut
        partner_ss = cls._create_partner("Alessandro")
        partner_ss_umlaut = cls._create_partner("Aleßandro")
        cls.ss_partners = partner_ss | partner_ss_umlaut

    @classmethod
    def _create_partner(cls, name):
        return cls.env["res.partner"].create({"name": name})

    @classmethod
    def _name_search_partner(cls, name):
        name_search_res = cls.env["res.partner"].name_search(name)
        return cls.env["res.partner"].browse([res[0] for res in name_search_res])

    @classmethod
    def _smart_search_partner(cls, name):
        return cls.env["res.partner"].search([("smart_search", "ilike", name)])

    def test_name_search(self):
        self.assertEqual(self._name_search_partner("Mae"), self.ae_partners)
        self.assertEqual(self._name_search_partner("Mä"), self.ae_partners)
        self.assertEqual(self._name_search_partner("Moe"), self.oe_partners)
        self.assertEqual(self._name_search_partner("Mö"), self.oe_partners)
        self.assertEqual(self._name_search_partner("Mue"), self.ue_partners)
        self.assertEqual(self._name_search_partner("Mü"), self.ue_partners)
        self.assertEqual(self._name_search_partner("Aless"), self.ss_partners)
        self.assertEqual(self._name_search_partner("Aleß"), self.ss_partners)

    def test_smart_search(self):
        self.assertEqual(self._smart_search_partner("Mae"), self.ae_partners)
        self.assertEqual(self._smart_search_partner("Mä"), self.ae_partners)
        self.assertEqual(self._smart_search_partner("Moe"), self.oe_partners)
        self.assertEqual(self._smart_search_partner("Mö"), self.oe_partners)
        self.assertEqual(self._smart_search_partner("Mue"), self.ue_partners)
        self.assertEqual(self._smart_search_partner("Mü"), self.ue_partners)
        self.assertEqual(self._smart_search_partner("Aless"), self.ss_partners)
        self.assertEqual(self._smart_search_partner("Aleß"), self.ss_partners)

    def test_domain_limit_and_unique_results(self):
        results = self.env["res.partner"].name_search(
            "Mue", domain=[("id", "in", self.ue_partners.ids)], limit=1
        )
        self.assertEqual(len(results), 1)
        self.assertIn(results[0][0], self.ue_partners.ids)
        results = self.env["res.partner"].name_search(
            "Mue", domain=[("id", "in", self.ae_partners.ids)]
        )
        self.assertFalse(results)
        results = self.env["res.partner"].name_search("Mue")
        ids = [record_id for record_id, _name in results]
        self.assertEqual(len(ids), len(set(ids)))

    def test_unordered_words_and_mixed_spelling(self):
        partners = self._create_partner("Mäller Mueller") | self._create_partner(
            "Maeller Mueller"
        )
        domain = [("id", "in", partners.ids)]
        results = self.env["res.partner"].name_search("Mueller Mäller", domain=domain)
        self.assertEqual({record_id for record_id, _name in results}, set(partners.ids))
        results = self.env["res.partner"].search(
            domain + [("smart_search", "ilike", "Mueller Mäller")]
        )
        self.assertEqual(results, partners)

    def test_other_operator(self):
        results = self.env["res.partner"].name_search("Müller", operator="=")
        self.assertEqual(
            [record_id for record_id, _name in results], self.ue_partners[1].ids
        )
