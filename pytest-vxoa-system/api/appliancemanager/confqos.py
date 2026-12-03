from api.appliancemanager.policy import Policy
from api.common.appliancerestsession import applianceGet, RestURL
from api.common.utils import netmaskConvertor
import time

class QoS(Policy):
    def __init__(self):
        super(QoS, self).__init__(["Configuration", "QoS Policies"])
        self.el = self.be.el['vxoa_conf_qos']
        time.sleep(3)
        self.tb(index=self.el['table hdr_prio'])

    def parseQoSRest(self, other_app='no'):
        """
        Return QoS data with a dict
        """
        qos = applianceGet(RestURL.QOS_MAPS, other_app)
        result = {}
        result['Active Map'] = qos['options']['activeMap']
        for m in list(qos['data'].keys()):
            result[m] = self.__getEntries(qos['data'][m]['prio'], other_app)
        return result
    
    def parseInitQoSRulesRest(self, other_app='no'):
        """
        Return init QoS rules data with a dict
        """
        init_qos = applianceGet(RestURL.INIT_QOS_RULES, other_app)
        return self.__getEntries(init_qos, other_app)
        
    def __getEntries(self, rest_data, other_app):
        tc = applianceGet(RestURL.TRAFFIC_CLASS, other_app)
        entries = []
        for rule in list(rest_data.values()):
            desc = self.parseMatchCriteria(rule['match']['0'])
            tc_key = str(rule['set']['0']['traffic_class'])
            tcname = tc_key if tc[tc_key]['name'] == '' else "%s - %s" % (tc_key, tc[tc_key]['name'])
            comment = rule['comment'] if 'comment' in rule else ''
            entries.append([str(rule['self']), desc, tcname, rule['set']['0']['lan_qos'], rule['set']['0']['wan_qos'], comment])
        return entries
    
    def restoreMap(self):
        """
        Restore map settings
        """
        sel_map = self.be.select(ui_name=self.ens['select select_map'])
        active_map = self.be.checkbox(ui_name=self.ens['checkbox active_map'])
        def_map = self.ens['text def_map_name']
        if def_map not in sel_map.options:
            self.addMap(def_map)
        sel_map.set(def_map)
        active_map.set(True)
        self.tb.delete()
        self.delAllMaps()
        self.be.button(ui_name=self.ens['button apply']).click()
        self.waitWaitingDialogInvisiable()
            
