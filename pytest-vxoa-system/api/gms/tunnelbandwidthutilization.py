from . report import TabReport

class TunnelBandwidthUtilization(TabReport):
    """
    Load Tunnel bandwidth utilization from UI
    """
    def __init__(self):
        super(TunnelBandwidthUtilization, self).__init__()
        self.el = self.be.el['gms_tunnel_bandwidth_utilization']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_bandwidth_utilization'],2)]
