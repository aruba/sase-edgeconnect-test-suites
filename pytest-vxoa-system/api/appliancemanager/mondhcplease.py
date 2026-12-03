from api.appliancemanager.appliancemgmt import ApplianceMgmt

class MonDhcpLease(ApplianceMgmt):
    def __init__(self):
        super(MonDhcpLease, self).__init__(["Monitoring", "DHCP Lease"])
        self.el = self.be.el['vxoa_monitor_dhcp_lease']