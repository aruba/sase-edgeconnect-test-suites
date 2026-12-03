from .report import TabReport

class DscpBandwidth(TabReport):
    """
    Load dscp bandwidth from UI
    """
    def __init__(self):
        super(DscpBandwidth, self).__init__()
        self.el = self.be.el['gms_dscp_bandwidth']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_summary'],5)]
