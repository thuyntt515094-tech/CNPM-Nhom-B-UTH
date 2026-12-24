from odoo import fields, models


class ErpKnowledgeSourceCase(models.Model):
    _name = 'erp.knowledge.source.case'
    _description = 'Knowledge Source Case (AI-02 Adapter)'

    name = fields.Char(required=True, index=True)
    source_system = fields.Char(required=True, copy=False, index=True)
    source_model = fields.Char(required=True, copy=False, index=True)
    source_record_id = fields.Char(required=True, copy=False, index=True)
    source_data_version = fields.Char(required=True, copy=False, index=True)
    business_key = fields.Char(required=True, copy=False, index=True)
    department_key = fields.Char(copy=False, index=True)
    department_name_snapshot = fields.Char(copy=False)
    owner_id = fields.Many2one('res.users', copy=False, index=True, ondelete='set null')
    assignee_id = fields.Many2one('res.users', copy=False, index=True, ondelete='set null')
    closed = fields.Boolean(required=True, default=False, copy=False, index=True)
    outcome_confirmed = fields.Boolean(required=True, default=False, copy=False, index=True)
    confirmed_result = fields.Text(copy=False)
    publish_permission = fields.Boolean(required=True, default=False, copy=False, index=True)
    contains_personal_data = fields.Boolean(required=True, default=False, copy=False, index=True)
    cutoff = fields.Datetime(required=True, default=fields.Datetime.now, copy=False, index=True)
    source_checksum = fields.Char(copy=False, index=True)
    last_synced_at = fields.Datetime(copy=False, index=True)
    note_ids = fields.One2many('erp.knowledge.source.case.note', 'source_case_id', string='Notes')
    company_id = fields.Many2one(
        'res.company',
        required=True,
        copy=False,
        index=True,
        ondelete='restrict',
        default=lambda self: self.env.company,
    )

    _unique_source_case_business_key = models.Constraint(
        'UNIQUE(company_id, business_key)',
        'Source case business key must be unique within a company.',
    )
    _unique_source_case_version = models.Constraint(
        'UNIQUE(source_system, source_record_id, source_data_version)',
        'A source record version must be unique within its source system.',
    )


class ErpKnowledgeSourceCaseNote(models.Model):
    _name = 'erp.knowledge.source.case.note'
    _description = 'Knowledge Source Case Note'
    _order = 'source_case_id, sequence, id'

    source_case_id = fields.Many2one(
        'erp.knowledge.source.case',
        required=True,
        copy=False,
        index=True,
        ondelete='restrict',
    )
    sequence = fields.Integer(required=True, default=10, index=True)
    content = fields.Text(required=True, copy=False)
    note_type = fields.Selection(
        [
            ('failed_step', 'Failed Step'),
            ('confirmed_step', 'Confirmed Step'),
            ('cause', 'Cause'),
            ('customer_info', 'Customer Info'),
        ],
        required=True,
        default='confirmed_step',
        index=True,
    )
    source_timestamp = fields.Datetime(copy=False, index=True)
    author_name_snapshot = fields.Char(copy=False)
    source_note_id = fields.Char(copy=False, index=True)
    is_redacted = fields.Boolean(required=True, default=False, copy=False, index=True)
    redaction_reason = fields.Text(copy=False)
    source_data_version = fields.Char(required=True, copy=False, index=True)
    company_id = fields.Many2one(
        'res.company',
        required=True,
        copy=False,
        index=True,
        ondelete='restrict',
        default=lambda self: self.env.company,
    )