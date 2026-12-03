from api.appliancemanager.appliancemgmt import ApplianceMgmt

class FlowRedirect(ApplianceMgmt):
    def __init__(self):
        super(FlowRedirect, self).__init__(["Monitoring", "Flow Redirection"])
        self.el = self.be.el['vxoa_monitor_flow_redirection']
        self.ftb = self.tb(table=self.el['section def_flow'])
        self.mtb = self.tb(table=self.el['section def_msg'])
