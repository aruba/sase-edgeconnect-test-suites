from api.appliancemanager.appliancemgmt import ApplianceMgmt

class PingTraceroute(ApplianceMgmt):
    def __init__(self):
        super(PingTraceroute, self).__init__(["Maintenance", "Ping / Traceroute"])
        self.el = self.be.el['vxoa_maintenance_ping_traceroute']
