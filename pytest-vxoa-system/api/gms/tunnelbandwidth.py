from .report import TabReport

class TunnelBandwidth(TabReport):
    """
    Load Tunnel Bandwidth from UI
    """
    def __init__(self):
        super(TunnelBandwidth, self).__init__()
        self.el = self.be.el['gms_tunnel_bandwidth']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_summary'],4)]
