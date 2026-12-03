from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL

class SslcaCerts(ApplianceMgmt):
    def __init__(self):
        super(SslcaCerts, self).__init__(["Configuration", "SSL CA Certificates"])
        self.el = self.be.el['vxoa_conf_sslcacerts']
        self.path = "resources/certs/"
        self.expath = "resources/certs/expiredcerts/"
    
    def parseSslCaCertsRest(self, other_app='no'):
        ret = []
        rest_data = applianceGet(RestURL.SSLCACERTS, other_app)
        if 'auth' in rest_data:
            for key in list(rest_data['auth'].keys()):
                ret.append([rest_data['auth'][key]['issuer'], rest_data['auth'][key]['subject'], rest_data['auth'][key]['valid_to'].replace("  "," ")])
        return ret

