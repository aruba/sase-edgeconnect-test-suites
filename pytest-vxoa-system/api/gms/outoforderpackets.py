from .report import TabReport

class OutoforderPackets(TabReport):
    """
    Load out of order packets from UI
    """
    def __init__(self):
        super(OutoforderPackets, self).__init__()
        self.el = self.be.el['gms_outof_order_packets']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_summary'],10)]
