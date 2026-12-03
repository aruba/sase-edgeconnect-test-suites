from .report import TabReport

class DebugTab(TabReport):
    def __init__(self):
        super(DebugTab, self).__init__()
        self.el = self.be.el['gms_admin_debug']
        self.menu_nav = [self.be.el['gms_main_menu']['link support'],self.be.el['gms_main_menu']['link tabs_orchestrator_debug']]
        
