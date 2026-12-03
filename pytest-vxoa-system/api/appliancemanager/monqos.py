from api.appliancemanager.appliancemgmt import ApplianceMgmt
import datetime

class MonQoS(ApplianceMgmt):
    def __init__(self):
        super(MonQoS, self).__init__(["Monitoring", "QoS"])
        self.el = self.be.el['vxoa_monitor_qos']
        self.dscp_tb = self.tb(table=self.be.icon(attr=self.el['icon dscp_tb']).xpath)
        self.tc_tb = self.tb(table=self.be.icon(attr=self.el['icon tc_tb']).xpath)

    def parseRest(self, data):
        results = []
        tt_map = {'0':'optimized-traffic', '1':'pass-through', '2':'pass-through-unshaped', '3':'all-traffic'}
        for tt in list(data.keys()):
            t_type = tt_map[tt]
            for sub_data in list(data[tt].keys()):
                t = data[tt][sub_data]
                mintime = datetime.datetime.fromtimestamp(t["minTime"] / 1000).strftime("%a %b %d %Y %H:%M:%S GMT-0700 (PDT)")
                maxtime = datetime.datetime.fromtimestamp(t["maxTime"] / 1000).strftime("%a %b %d %Y %H:%M:%S GMT-0700 (PDT)")
                results.append([t_type, sub_data, str(t['lrx']), str(t['wtx']), str(t['wrx']), str(t['ltx']), str(t['lrxPkts']), str(t['wtxPkts']), str(t['wrxPkts']), str(t['ltxPkts']), mintime, maxtime, ''])
        return results
