from api.appliancemanager.policy import Policy
from api.common.appliancerestsession import RestURL, applianceGet
from api.common.utils import netmaskConvertor
from conftest import assert_equal
from conftest import assert_false
from conftest import assert_true

class Nat(Policy):
    def __init__(self):
        super(Nat, self).__init__(["Configuration", "NAT Policies"])
        self.el = self.be.el['vxoa_conf_nat_policy']
        self.tb(index=self.el['table priority'])
        self.rest = RestURL.NAT_MAPS
        self.apply_sec = None

    def parseRestData(self, rest_data):
        results = []
        for rule in list(rest_data.values()):
            desc = self.parseMatchCriteria(rule['match']['0'])
            nat_type = rule['set']['0']['nat_type']
            nat_dir = rule['set']['0']['nat_dir']
            nat_ip = 'tunnel' if rule['set']['0']['nat_ip'] == 'tunnel_endpoint' else rule['set']['0']['nat_ip']
            nat_ip_fallback = rule['set']['0']['nat_ip_fallback']
            results.append([str(rule['self']),desc,nat_type,nat_dir,nat_ip,nat_ip_fallback,rule['comment']])
        return results
        
    def getMapsDataFromRest(self, other_app='no'):
        """
        Return a dict like this:
        {u'map1': [['65535', u'', u'ip', u'0.0.0.0/0', u'0.0.0.0/0', u'any', '0:0', u'any', u'any', 'balanced', True, True, True, '', 'none']]}
        """
        opt = applianceGet(RestURL.NAT_MAPS, other_app)
        result = {}
        for m in list(opt['data'].keys()):
            result[m] = self.parseRestData(opt['data'][m]['prio'])
        return result

    def getActiveMapNameFromRest(self, other_app='no'):
        """
        Return active map name.
        """
        nat = applianceGet(RestURL.NAT_MAPS, other_app)
        return nat['options']['activeMap']
    
    def getMaxNatRulesFromRest(self, other_app='no'):
        return applianceGet(RestURL.SCALARS, other_app)['maxNatMapEntries']
    
    def getCurTotalRulesFromRest(self, other_app='no'):
        maps = self.getMapsDataFromRest(other_app)
        num = 0
        for val in list(maps.values()):
            num += (len(val)-1)
        return num
    
    def getDefRulesFromRest(self, other_app='no'):
        """
        Return a list like this:
        [['65535', u'', u'ip', u'0.0.0.0/0', u'0.0.0.0/0', u'any', '0:0', u'any', u'any', 'balanced', True, True, True, '', 'none']]
        """
        opt = applianceGet(RestURL.NAT_MAPS, other_app)
        def_val = [x for x in self.parseRestData(opt['data']['map1']['prio']) if x[0] == '65535']
        def_val[0][1] = 'Protocol ip'
        return def_val
    
    def getRuleSumFromUI(self):
        """
        Get rules summary from web page, return it.
        Return value: like '2/300 rules used'.
        """
        total_text = self.ui.getLocator("nat_rule_sum").text
        sum_info = total_text.replace(self.ens['button add_rule'], '')
        return sum_info.strip()
    
    def verifyBtnStat(self, status):
        if self.apply_sec == None:
            self.apply_sec = self.be.icon(attr=self.el['icon ctn_apply']).xpath
        assert_equal(self.be.button(ui_name=self.ens['button def_apply'], section=self.apply_sec).is_enabled(), status[0])
        assert_equal(self.be.button(ui_name=self.ens['button def_cancel'], section=self.apply_sec).is_enabled(), status[1])
    
    def applyAndVerifyMsg(self):
        self.verifyBtnStat([True, True])
        self.be.button(ui_name=self.ens['button def_apply'], section=self.apply_sec).click()
        self.waitWaitingDialogInvisiable()
        assert_true(self.be.text(ui_name=self.ens['text apply_success_msg']).is_displayed())
        #msg_bar = self.be.icon(attr=self.be.el['common_element']['icon global_msg'], comment="Global Message")
        #assert_true(msg_bar.is_displayed())
        #assert_equal(msg_bar.text, self.ens['text apply_success_msg'])
        self.verifyBtnStat([False, False])
