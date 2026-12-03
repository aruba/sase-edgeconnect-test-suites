from .report import TabReport

class TunnelPacketCounts(TabReport):
    """
    Load Tunnel Packet Counts from UI
    """
    def __init__(self):
        super(TunnelPacketCounts, self).__init__()
        self.el = self.be.el['gms_tunnel_packet_counts']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_packet_count'],2)]
