from .report import TabReport

class RemoveFromOrchAndAccount(TabReport):
    """
    Load remove orchestrator and account from UI
    """
    def __init__(self):
        super(RemoveFromOrchAndAccount, self).__init__()
        self.el = self.be.el['gms_remove_from_orch_and_account']
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link mtn_remove_from_orch_acc']]

