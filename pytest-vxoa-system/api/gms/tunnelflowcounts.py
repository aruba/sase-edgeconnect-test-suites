from .report import TabReport

class TunnelFlowCounts(TabReport):
    """
    Load Tunnel flow count from UI
    """
    def __init__(self):
        super(TunnelFlowCounts, self).__init__()
        self.el = self.be.el['gms_tunnel_flow_counts']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],self.be.el['gms_main_menu']['link tabs_tunnel_counts']]
