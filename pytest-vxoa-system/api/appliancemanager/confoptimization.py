from api.appliancemanager.policy import Policy
from api.common.appliancerestsession import applianceGet, RestURL
from api.common.utils import netmaskConvertor

class Optimization(Policy):
    def __init__(self):
        super(Optimization, self).__init__(["Configuration", "Optimization Policies"])
        self.el = self.be.el['vxoa_conf_opt']
        self.tb(index=self.el['table hdr_prio'])
        
    def parseRestData(self, rest_data):
        nmt = {0:'disabled', 1:'balanced', 3:'maximize reduction', 2:'minimize latency'}
        results = []
        for rule in list(rest_data.values()):
            desc = self.parseMatchCriteria(rule['match']['0'])
            netmem_mode = nmt[rule['set']['0']['netmem_mode']]
            header_ena = rule['set']['0']['header_ena']
            payload_ena = rule['set']['0']['payload_ena']
            tcp_accel = rule['set']['0']['proxy_type'] != 'none'
            proxy_type = rule['set']['0']['proxy_type']
            comment = rule['comment'] if 'comment' in rule else ''
            if proxy_type == 'tcp-only':
                proxy_type = 'none'
            results.append([str(rule['self']),desc,netmem_mode,header_ena,payload_ena,tcp_accel,'',proxy_type,comment])
        return results
        
    def getMapsDataByRest(self, other_app='no'):
        """
        Return a dict like this:
        {u'map1': [['65535', u'', u'ip', u'0.0.0.0/0', u'0.0.0.0/0', u'any', '0:0', u'any', u'any', 'balanced', True, True, True, '', 'none']]}
        """
        opt = applianceGet(RestURL.OPTIMIZATION_MAPS, other_app)
        result = {}
        for m in list(opt['data'].keys()):
            result[m] = self.parseRestData(opt['data'][m]['prio'])
        return result
       
    def getActiveMapNameByRest(self, other_app='no'):
        """
        Return active map name.
        """
        opt = applianceGet(RestURL.OPTIMIZATION_MAPS, other_app)
        return opt['options']['activeMap']
        
    def getAccelDetailsByRest(self, other_app='no'):
        """
        Return a dict like this:
        {u'map1': {'65535': [True, True, True, True, False, '8', '9', 'optimized', '64000', '64000']}}
        """
        wcct = {1:'standard', 2:'optimized', 3:'aggressive'}
        opt = applianceGet(RestURL.OPTIMIZATION_MAPS, other_app)
        result = {}
        for m in list(opt['data'].keys()):
            result[m] = {}
            for prio in list(opt['data'][m]['prio'].keys()):
                adv = opt['data'][m]['prio'][prio]['set']['0']['adv_options']
                result[m][prio] = [bool(adv['tcp_mss_cap']), bool(adv['tcp_coalesce']), bool(adv['tcp_lan_opt']), bool(adv['tcp_rpol_override']), \
                bool(adv['tcp_auto_reset']), bool(adv['tcp_ibl']), bool(adv['tcp_e2efin']), str(adv['wan_window_scale_factor']), str(adv['slow_lan_threshold']), \
                wcct[adv['wan_congestion_control']], str(adv['l2w_buf_max']/1000), str(adv['w2l_buf_max']/1000), str(adv['tcp_slowlan_winpenalty']), str(adv['tcp_lanside_wsfclamp']), \
                str(adv['tcp_persistdrop']), str(adv['tcp_keepintvl']), str(adv['tcp_keepcnt']), str(adv['tcp_keepidle'])]
        return result
                
        
    def getDefRulesByRest(self, other_app='no'):
        """
        Return a list like this:
        [['65535', u'', u'ip', u'0.0.0.0/0', u'0.0.0.0/0', u'any', '0:0', u'any', u'any', 'balanced', True, True, True, '', 'none']]
        """
        opt = applianceGet(RestURL.INIT_OPT_RULES, other_app)
        return self.parseRestData(opt)
        
    def convert2BoolForRule(self, drive_data):
        """
        Convert string "True" or "False" to bool.
        """
        drive_data = list(drive_data)
        drive_data.insert(3, eval(drive_data.pop(3)))
        drive_data.insert(4, eval(drive_data.pop(4)))
        drive_data.insert(5, eval(drive_data.pop(5)))
        return drive_data
        
    def parseData(self,rest_data):
        nmt = {0:'disabled', 1:'balanced', 3:'maximize reduction', 2:'minimize latency'}
        results = {}
        results['Active Map'] = rest_data['options']['activeMap']
        for map_name in list(rest_data['data'].keys()):
            results[map_name] = []
            for rule in list(rest_data['data'][map_name]['prio'].values()):
                desc = self.parseMatchCriteria(rule['match']['0'])
                netmem_mode = nmt[rule['set']['0']['netmem_mode']]
                header_ena = rule['set']['0']['header_ena']
                payload_ena = rule['set']['0']['payload_ena']
                tcp_accel = rule['set']['0']['proxy_type'] != 'none'
                proxy_type = rule['set']['0']['proxy_type']
                comment = rule['comment'] if 'comment' in rule else ''
                if proxy_type == 'tcp-only':
                    proxy_type = 'none'
                results[map_name].append([str(rule['self']),desc,netmem_mode,header_ena,payload_ena,tcp_accel,'',proxy_type,comment])
        return results
