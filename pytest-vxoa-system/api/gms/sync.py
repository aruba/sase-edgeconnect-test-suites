from .report import TabReport
import time

class Sync(TabReport):
    """
    Load Sync Appliances dialog from UI
    """
    def __init__(self):
        super(Sync, self).__init__()
        self.el = self.be.el['gms_sync']
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link mtn_sync']]
        self.tb = self.tb(table=self.el['text title'])
