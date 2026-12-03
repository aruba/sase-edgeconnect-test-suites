from .report import TabReport

class RemoveFromOrch(TabReport):
    def __init__(self):
        super(RemoveFromOrch, self).__init__()
        self.el = self.be.el['gms_remove_from_orch']
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link mtn_remove_from_orch']]
