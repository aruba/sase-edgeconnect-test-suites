from .report import TabReport

class RebootShutdown(TabReport):
    """
    Load Reboot/Shutdown dialog from UI
    """
    def __init__(self):
        super(RebootShutdown, self).__init__()
        self.el = self.be.el['gms_reboot_shutdown_dialog']
        self.tb(index=self.el['table mgmt_ip_grp_name']) 
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link mtn_reboot_shutdown']]
