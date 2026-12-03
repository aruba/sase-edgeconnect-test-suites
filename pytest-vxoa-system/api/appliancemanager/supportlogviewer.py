from api.appliancemanager.appliancemgmt import ApplianceMgmt

class SupportLogViewer(ApplianceMgmt):
    def __init__(self):
        super(SupportLogViewer, self).__init__(["Support", "Log Viewer"])
        self.el = self.be.el['vxoa_support_log_viewer']
