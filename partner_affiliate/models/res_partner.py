# Copyright 2012 Camptocamp SA - Yannick Vaucher
# Copyright 2018 brain-tec AG - Raul Martin
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    # Modify core's field
    child_ids = fields.One2many(
        # Same than core's, but with is_company == False
        domain=[("active", "=", True), ("is_company", "=", False)]
    )

    affiliate_ids = fields.One2many(
        comodel_name="res.partner",
        inverse_name="parent_id",
        string="Affiliates",
        # Same than core's child_ids, but with is_company == True
        domain=[("active", "=", True), ("is_company", "=", True)],
        context={"active_test": False},
    )

    def _fields_sync(self, values):
        # OVERRIDE: an affiliate is a company with its own address. Core treats
        # any partner of type "contact" with a parent as sharing the parent's
        # address: it copies the parent's address on save and pushes the
        # affiliate's address edits up to the parent. Only keep the sync down
        # to the affiliate's own contacts. Commercial fields are not concerned:
        # a company is its own commercial entity.
        if self.is_company and self.parent_id:
            return self._children_sync(values)
        return super()._fields_sync(values)
