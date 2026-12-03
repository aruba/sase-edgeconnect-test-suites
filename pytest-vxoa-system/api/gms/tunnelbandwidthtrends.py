from .report import TabReport

class TunnelBandwidthTrends(TabReport):
    """
    Load Tunnel bandwidth trends from UI
    """
    def __init__(self):
        super(TunnelBandwidthTrends, self).__init__()
        self.el = self.be.el['gms_tunnel_bandwidth_trends']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_bandwidth_trends'],3)]
