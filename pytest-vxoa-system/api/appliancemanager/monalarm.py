from api.appliancemanager.appliancemgmt import ApplianceMgmt
import time

class MonAlarm(ApplianceMgmt):
    def __init__(self):
        super(MonAlarm, self).__init__(["Monitoring", "Alarms"])
        self.el = self.be.el['vxoa_monitor_alarm']
        self.tb(index=self.el['table id'])
        
    def parseRest(self, rest_data):
        results = []
        severity = {1:'Warning',2:'Minor',3:'Major',4:'Critical'}
        for entry in rest_data['outstanding']:
            time_str = time.strftime("%d %b %Y %H:%M %Z", time.localtime(entry['time']/1000))
            results.append([time_str, str(entry['sequenceId']), severity[entry['severity']], entry['source'], entry['description'], entry['recommendation'], entry['acknowledged']])
        return results
