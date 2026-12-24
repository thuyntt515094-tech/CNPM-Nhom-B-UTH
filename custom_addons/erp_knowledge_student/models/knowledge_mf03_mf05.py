from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class ErpKnowledgeArticleLink(models.Model):
    _name = 'erp.knowledge.article.link'
    _description = 'Knowledge Article Link'

    name = fields.Char()
    source_article_id = fields.Many2one(
        'erp.knowledge.article',
        required=True,
        copy=False,
        index=True,
        ondelete='restrict',
    )
    target_article_id = fields.Many2one(
        'erp.knowledge.article',
        copy=False,
        index=True,
        ondelete='restrict',
    )
    target_type = fields.Selection(
        [
            ('article', 'Article'),
            ('attachment', 'Attachment'),
            ('document', 'Document'),
            ('case', 'Case'),
            ('url', 'URL'),
        ],
        required=True,
        default='article',
        index=True,
    )
    target_model = fields.Char(copy=False, index=True)
    target_res_id = fields.Integer(copy=False, index=True)
    target_url = fields.Char(copy=False)
    relation_type = fields.Selection(
        [
            ('related', 'Related'),
            ('prerequisite', 'Prerequisite'),
            ('replaces', 'Replaces'),
            ('reference', 'Reference'),
        ],
        required=True,
        default='related',
        index=True,
    )
    description = fields.Text()
    active = fields.Boolean(default=True, required=True, index=True)
    company_id = fields.Many2one(
        'res.company',
        required=True,
        copy=False,
        index=True,
        ondelete='restrict',
        default=lambda self: self.env.company,
    )

    @api.constrains('source_article_id', 'target_article_id', 'target_type')
    def _check_duplicate_and_self_link(self):
        for rec in self:
            if rec.target_type == 'article':
                if not rec.target_article_id:
                    raise ValidationError(_('Target article is required when target type is Article.'))
                if rec.source_article_id.id == rec.target_article_id.id:
                    raise ValidationError(_('An article cannot link to itself.'))
                dup = self.search_count([
                    ('id', '!=', rec.id),
                    ('source_article_id', '=', rec.source_article_id.id),
                    ('target_article_id', '=', rec.target_article_id.id),
                    ('relation_type', '=', rec.relation_type),
                    ('active', '=', True),
                ])
                if dup:
                    raise ValidationError(_('Duplicate active link already exists between these articles.'))

    def action_get_safe_target_display(self):
        """Return safe label without leaking metadata if target is unauthorized or archived."""
        self.ensure_one()
        if self.target_type == 'article' and self.target_article_id:
            try:
                target = self.target_article_id
                target.check_access('read')
                if target.state == 'archived':
                    return {'status': 'archived', 'label': _('Historical / Archived'), 'replacement_id': target.replacement_article_id.id}
                return {'status': 'available', 'label': target.name, 'replacement_id': False}
            except Exception:
                return {'status': 'unavailable', 'label': _('Unavailable'), 'replacement_id': False}
        return {'status': 'available', 'label': self.name or self.target_url or _('External Reference'), 'replacement_id': False}


class ErpKnowledgeFeedback(models.Model):
    _name = 'erp.knowledge.feedback'
    _description = 'Knowledge Article Feedback'

    article_id = fields.Many2one(
        'erp.knowledge.article',
        required=True,
        copy=False,
        index=True,
        ondelete='restrict',
    )
    version_id = fields.Many2one(
        'erp.knowledge.article.version',
        required=True,
        copy=False,
        index=True,
        ondelete='restrict',
    )
    user_id = fields.Many2one(
        'res.users',
        required=True,
        copy=False,
        index=True,
        ondelete='restrict',
        default=lambda self: self.env.user,
    )
    is_helpful = fields.Boolean(required=True, default=True, copy=False, index=True)
    reason = fields.Text()
    feedback_at = fields.Datetime(required=True, default=fields.Datetime.now, copy=False, index=True)
    company_id = fields.Many2one(
        'res.company',
        required=True,
        copy=False,
        index=True,
        ondelete='restrict',
        default=lambda self: self.env.company,
    )

    _unique_feedback_user_article = models.Constraint(
        'UNIQUE(user_id, article_id)',
        'A user can have only one current feedback per article.',
    )

    @api.constrains('article_id', 'version_id')
    def _check_version_belongs_to_article(self):
        for rec in self:
            if rec.version_id.article_id.id != rec.article_id.id:
                raise ValidationError(_('Feedback version must belong to the selected article.'))


class ErpKnowledgeArchiveRequest(models.Model):
    _name = 'erp.knowledge.archive.request'
    _description = 'Knowledge Archive Request'

    article_id = fields.Many2one(
        'erp.knowledge.article',
        required=True,
        copy=False,
        index=True,
        ondelete='restrict',
    )
    version_id = fields.Many2one(
        'erp.knowledge.article.version',
        required=True,
        copy=False,
        index=True,
        ondelete='restrict',
    )
    requester_id = fields.Many2one(
        'res.users',
        required=True,
        copy=False,
        index=True,
        ondelete='restrict',
        default=lambda self: self.env.user,
    )
    reason = fields.Text(required=True, copy=False)
    replacement_article_id = fields.Many2one(
        'erp.knowledge.article',
        copy=False,
        index=True,
        ondelete='restrict',
    )
    state = fields.Selection(
        [
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
            ('cancelled', 'Cancelled'),
        ],
        required=True,
        default='pending',
        copy=False,
        index=True,
    )
    decider_id = fields.Many2one('res.users', copy=False, index=True, ondelete='restrict')
    decision_reason = fields.Text(copy=False)
    requested_at = fields.Datetime(required=True, default=fields.Datetime.now, copy=False, index=True)
    decided_at = fields.Datetime(copy=False, index=True)
    company_id = fields.Many2one(
        'res.company',
        required=True,
        copy=False,
        index=True,
        ondelete='restrict',
        default=lambda self: self.env.company,
    )

    def action_approve(self, decision_reason=''):
        for rec in self:
            if rec.state != 'pending':
                raise UserError(_('Only pending archive requests can be approved.'))
            if rec.requester_id.id == self.env.user.id:
                raise UserError(_('Requester cannot approve their own archive request.'))
            rec.write({
                'state': 'approved',
                'decider_id': self.env.user.id,
                'decision_reason': decision_reason,
                'decided_at': fields.Datetime.now(),
            })
            rec.article_id.write({
                'state': 'archived',
                'archived_at': fields.Datetime.now(),
                'archive_reason': rec.reason,
                'replacement_article_id': rec.replacement_article_id.id or False,
            })

    def action_reject(self, decision_reason=''):
        for rec in self:
            if rec.state != 'pending':
                raise UserError(_('Only pending archive requests can be rejected.'))
            rec.write({
                'state': 'rejected',
                'decider_id': self.env.user.id,
                'decision_reason': decision_reason,
                'decided_at': fields.Datetime.now(),
            })