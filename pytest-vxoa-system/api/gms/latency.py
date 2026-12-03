from .report import TabReport

class Latency(TabReport):
    """
    Load latency from UI
    """
    def __init__(self):
        super(Latency, self).__init__()
        self.el = self.be.el['gms_latency']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_summary'],9)]
