from .report import TabReport

class TunnelsSummary(TabReport):
    """
    Load tunnel summary from UI
    """
    def __init__(self):
        super(TunnelsSummary, self).__init__()
        self.el = self.be.el['gms_tunnels_summary']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],self.be.el['gms_main_menu']['link tabs_tunnels_summary']]
