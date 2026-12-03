from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL, appliancePost
import re

class SaasOpt(ApplianceMgmt):
    def __init__(self):
        super(SaasOpt, self).__init__(["Configuration", "SaaS Optimization"])
        self.el = self.be.el['vxoa_conf_saasopt']
        self.tb(index=self.el['table hdr_appname'])
        self.path = "resources/certs/"

    def getRttCalcIntRange(self):
        """
        :return: tuple with 2 number. (x, y).
        """
        pattern = ".*(\d+)\D+(\d+)"
        m = re.match(pattern, self.el['text def_rtt_calc_int_hint'])
        return (int(m.group(1)), int(m.group(2)))

    def parseCloudApplicationsConfRest(self, other_app='no'):
        ret = {}
        rest_data = applianceGet(RestURL.CLOUD_APPLICATIONS_CONFIG, other_app)
        ret['rtt_interval'] = int(rest_data['rtt_interval'])/60
        ret['enable'] = rest_data['enable']
        if ret['enable']:
            ret['apps'] = []
            for app in rest_data['application']:
                ret['apps'].append([rest_data['application'][app]['app_name'],
                                    rest_data['application'][app]['client_enabled'],
                                    rest_data['application'][app]['enabled'],
                                    rest_data['application'][app]['rtt_threshold'],
                                    sorted(rest_data['application'][app]['domain'].values()) if 'domain' in rest_data['application'][app] else []])
            ret['apps'].sort()
        return ret

    def parseSslSubstituteCertRest(self, other_app='no'):
        rest_data = applianceGet(RestURL.SSLSUBSTITUTECERT, other_app)
        return rest_data

    def getBuiltinCertSN(self):
        return self.getBuiltinCert()['serial']

    def getBuiltinCert(self):
        certs = list(self.parseSslSubstituteCertRest()['sslcert']['signing'].values())
        builtin_ca = [x for x in certs if x['builtin'] == 'true'][0]
        return builtin_ca

    def sslSubstituteCertExport(self, id, other_app='no'):
        data = {
            "certId": id,
            "exportKey": True,
            "keyPassphrase": ""
        }
        rest_data = appliancePost(RestURL.SSLSUBSTITUTECERT_EXPORT, data, other_app)
        return rest_data

    def getCustomCACert(self):
        certs = list(self.parseSslSubstituteCertRest()['sslcert']['signing'].values())
        custom_ca = [x for x in certs if x['builtin'] == 'false']
        if custom_ca:
            return custom_ca[0]
        else:
            return None
