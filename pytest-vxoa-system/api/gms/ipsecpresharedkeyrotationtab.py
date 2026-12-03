from .report import TabReport

class IpsecPresharedKeyRotationtab(TabReport):
    def __init__(self):
        super(IpsecPresharedKeyRotationtab, self).__init__()
        self.el = self.be.el['gms_ipsec_preshared_key_rotation']
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_ipsec_key_rotation']]
