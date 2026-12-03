from .report import TabReport
from api.common.appliancerestsession import RestURL

class LinkIntegrityTesttab(TabReport):
    """
    Load link intergrity test tab from UI
    """
    def __init__(self):
        super(LinkIntegrityTesttab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link mtn_link_integrity_test']]
        self.el = self.be.el['gms_link_integrity_test']
