from .report import TabReport

class AuditlogsTab(TabReport):
    def __init__(self):
        super(AuditlogsTab,self).__init__()
        self.el = self.be.el['gms_audit_logs']
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_audit_logs']]

