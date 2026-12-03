from api.appliancemanager.appliancemgmt import ApplianceMgmt

class SystemInfo(ApplianceMgmt):
    def __init__(self):
        super(SystemInfo, self).__init__(["Maintenance", "System Information"])
        self.el = self.be.el['vxoa_maintenance_systeminfo']
        
    def parseRest(self, rest_data):
        info = {}
        info[self.el['text info_hostname']] = rest_data["hostName"]
        info[self.el['text info_vxoa_id']] = rest_data["applianceid"]
        info[self.el['text info_model']] = rest_data["model"]
        info[self.el['text info_status']] = rest_data["status"]
        info[self.el['text info_uptime']] = rest_data["uptime"]
        info[self.el['text info_datetime']] = rest_data["datetime"]
        info[self.el['text info_release']] = rest_data["release"]
        info[self.el['text info_serial']] = rest_data["serial"]
        return info
