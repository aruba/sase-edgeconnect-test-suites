from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL

class SslCerts(ApplianceMgmt):
    def __init__(self):
        super(SslCerts, self).__init__(["Configuration", "SSL Certificates"])
        self.el = self.be.el['vxoa_conf_sslcerts']
        self.path = "resources/certs/"
    
    def parseSslCertsRest(self, other_app='no'):
        ret = []
        rest_data = applianceGet(RestURL.SSLCERTS, other_app)
        if 'host' in rest_data['state']:
            for key,val in list(rest_data['state']['host'].items()):
                ret.append([val['issuer'], val['subject'], val['valid_to'].replace("  "," ")])
        return ret
