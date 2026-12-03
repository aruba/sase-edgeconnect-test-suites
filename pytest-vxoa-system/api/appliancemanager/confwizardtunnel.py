from api.appliancemanager.confwizard import InitConfWizard

class ConfWizardTunnel(InitConfWizard):
    def __init__(self):
        super(ConfWizardTunnel, self).__init__()
        self.el = self.be.el['vxoa_conf_wizard_tunnel']
        self.el.update(self.be.el['vxoa_conf_wizard_common'])
        self.nextToCfgTab(self.el['text step8_desc'])
        self.tb(index=self.el['table hdr_name'])
        
    def parseRest(self, rest):
        results = []
        for t in list(rest.keys()):
            if t in ['default', 'pass-through', 'pass-through-unshaped']: continue
            mode = 'ipsec' if rest[t]['ipsec_enable'] else rest[t]['mode']
            results.append([rest[t]['alias'], rest[t]['source'], rest[t]['destination'], mode])
        return results
