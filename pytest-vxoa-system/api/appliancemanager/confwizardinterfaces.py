from api.appliancemanager.confwizard import InitConfWizard

class ConfWizardInterfaces(InitConfWizard):
    def __init__(self):
        super(ConfWizardInterfaces, self).__init__()
        self.el = self.be.el['vxoa_conf_wizard_interfaces']
        self.el.update(self.be.el['vxoa_conf_wizard_common'])
        self.tb(index=self.el['table hdr_name'])
        self.nextToCfgTab(self.el['text step2_desc'])
        
    def parseRest(self, rest):
        results = []
        status = {True: "up", False: "down"}
        for entry in rest['ifInfo']:
            name = entry['ifname']
            if name == "bvi0" or name == "bvi1": continue
            oper = status[entry['oper']]
            public_ip = entry['publicIp'] if 'publicIp' in entry else ''
            results.append([name, oper, public_ip, entry['speed'], entry['duplex'], str(entry['mtu']), entry['mac']])
        return results
