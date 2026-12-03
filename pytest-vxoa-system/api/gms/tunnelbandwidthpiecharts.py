from .report import TabReport

class TunnelBandwidthPieCharts(TabReport):
    """
    Load Tunnel Bandwidth Pie Charts from UI
    """
    def __init__(self):
        super(TunnelBandwidthPieCharts, self).__init__()
        self.el = self.be.el['gms_tunnel_bandwidth_pie_charts']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_pie_charts'],2)]
