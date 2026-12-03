from api.appliancemanager.appliancemgmt import ApplianceMgmt

class SupportDebug(ApplianceMgmt):
    def __init__(self):
        super(SupportDebug, self).__init__(["Support", "Debug Files"])
        self.el = self.be.el['vxoa_support_debug_files']
        self.tb(index=self.el['table file_name'])
    
    def parseRest(self, rest):
        results = []
        file_type = {'log':'Logs','debugDump':'Sys Dump','snapshots':'Snapshot','tcpDump':'TCP Dump','techDump':'Show Tech', 'debugFile': 'debugFile'}
        for key in list(rest.keys()):
            for file_entry in rest[key]:
                if key != 'debugDump' or file_entry['name'].startswith('sysdump-'):
                    results.append([file_type[key], file_entry['name']])
        return results
