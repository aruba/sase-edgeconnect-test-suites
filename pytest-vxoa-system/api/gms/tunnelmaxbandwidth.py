from .report import TabReport

class TunnelMaxBandwidth(TabReport):
    """
    Load Tunnel max bandwidth from UI
    """
    def __init__(self):
        super(TunnelMaxBandwidth, self).__init__()
        self.el = self.be.el['gms_tunnel_max_bandwidth']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_max_bandwidth'],2)]
