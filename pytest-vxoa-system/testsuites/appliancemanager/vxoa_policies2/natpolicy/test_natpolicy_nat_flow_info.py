import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_nat_flow_info
]
class TestNATPolicyNATFlowInfo(unittest.TestCase):
    """
    Verify source nat for inbound works well.
    author: bdong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.step.genStep('Disable NAT policy.')
        spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        enableDefNATPolicy(spsession)
        spsession.close()
        
    def __verifyFlowIsNated(self, exp_info):
        flow_num = len(exp_info)
        self.cfs.be.select(ui_name=self.cfs.el['select def_protocol']).set('icmp')
        self.cfs.be.inputbox(ui_name=self.cfs.el['inputbox def_ip2']).set(self.tgs[0]['datapath_ip'])
        time.sleep(5)
        btn_refresh = self.cfs.be.icon(attr=self.cfs.el['icon refresh_btn'])
        btn_refresh.click(3)
        #time_sec = 0
        #result = False
        #while time_sec < 60:
            #if 'IN PROGRESS' in self.cfs.tb.data(self.cfs.el['table status'])[-1][0]:
                #time_sec += 3
                #btn_rfrsh.click()
            #else:
                #time_sec += 60
                #result = True
        #assert_true(result)
        
        for i, j in enumerate(exp_info):
            self.step.genStep('Verify nat information of %s flow is right.' % j[2])
            self.cfs.tb.select(row=i+1, column=self.cfs.el['table def_detail'])
            time.sleep(3)
            #nat_info = self.cfs.getFlowDetail('NAT Info')
            nat_info = self.cfs.getFlowDetail('NAT')
            assert_equal(j, [nat_info['NAT']['Priority in Map'], nat_info['NAT']['NAT type'],
                             nat_info['NAT']['NAT direction']])
            #assert_equal(j, [nat_info['Policy NAT']['Priority in Map'], nat_info['Policy NAT']['NAT type'],
            #                 nat_info['Policy NAT']['NAT direction']])
            # detail_port = nat_info['Policy NAT']['NAT Port']
            self.cfs.be.button(ui_name=self.cfs.el['button close'], section=self.cfs.be.icon(attr=self.cfs.el['icon detail_btn']).xpath).click(2)
        
    def test_natpolicy_nat_flow_info(self):
        self.step.genStep('Click icon of "Advanced Setings".')
        self.nat = Nat()
        self.natel = dict(list(self.nat.el.items())+list(self.nat.ens.items()))
        self.apply_sec = self.nat.be.icon(attr=self.natel['icon ctn_apply']).xpath
        self.ctn_sec = self.nat.be.icon(attr=self.natel['icon ctn_sec']).xpath
        self.tgs = createAllTgInfos()
        self.nat.be.icon(attr=self.natel['icon adv_btn'], section=self.ctn_sec).click(1)
        
        self.step.genStep('Clear nat rules of default map.')
        self.nat.tb.delete()
        
        self.step.genStep('Create a new rule and set the source nat for inbound flow.')
        self.nat.be.button(ui_name=self.natel['button add_rule'], section=self.ctn_sec).click(0.5)
        self.new_pri = new_pri = str(random.randint(10, 39990))
        self.nat.tb.set(value={self.natel['table priority']:new_pri, self.natel['table nat_type']:'source-nat', self.natel['table nat_direction']:'inbound'})
        self.nat.applyAndVerifyMsg()
        
        self.step.genStep('Generate a ping flow from tgb to tga.')
        time.sleep(20)
        pinging(self.tgs[1], self.tgs[0])
        
        self.step.genStep('Switch to monitor flow page.')
        self.cfs = CurrentFlows()
        
        time.sleep(5)
        self.__verifyFlowIsNated([[new_pri, 'source-nat', 'inbound']])
        
        self.step.genStep('Clear the ping flow.')
        pingAbort(self.tgs[1])
        
        self.step.genStep('Add new route policy and change set action of destination to passthrough.')
        # self.rt = Route()
        # self.rt.tb.delete()
        # self.rt.be.button(ui_name=self.rt.el['button def_add_entry']).click()
        # self.rt.tb.set(value={self.rt.el['table hdr_prio']:new_pri, self.rt.el['table hdr_dest']:'pass-through'})
        # self.rt.be.button(ui_name=self.rt.el['button def_apply']).click()
        # self.rt.waitWaitingDialogInvisiable()
        route_rules = applianceGetByIndex(RestURL.ROUTE_MAPS, 'a')
        self.org_rules = copy.deepcopy(route_rules)
        self.org_rules['options'] = {'merge': False, 'templateApply': False, 'selectedMap': 'map1',
                                     'activeMap': 'map1'}
        new_policy = dict(comment='', self=new_pri, set={
            '0': {'tun_pri': '', 'drop_ena': False, 'self': 0, 'auto_mod': 'default',
                   'down_action': 'pass-through', 'passthru_shape_ena': True, 'auto_ena': False, 'auto_overlay': 0,
                   'passthru_ena': True, 'peer': '', 'auto_prefif': 'none'}}, gms_marked=False,
                          match={'0': {'self': 0, 'acl': ''}})
        route_rules['data']['map1']['prio'][new_pri] = new_policy
        appliancePostByIndex(RestURL.ROUTE_MAPS, route_rules, 'a')
        
        self.step.genStep('Change NAT derection to "Outband".')
        self.nat.menu.select()
        time.sleep(5)
        self.nat.be.icon(attr=self.natel['icon adv_btn'], section=self.ctn_sec).click(1)
        self.nat.tb.set(row=new_pri, value={self.natel['table nat_direction']:'outbound'})
        self.nat.applyAndVerifyMsg()
        
        self.step.genStep('Generate a ping flow from tga to tgb.')
        time.sleep(20)
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep('Switch to monitor flow page.')
        self.cfs.menu.select()
        
        self.__verifyFlowIsNated([[new_pri, 'source-nat', 'outbound']])
        
        self.step.genStep('Clear the ping flow.')
        pingAbort(self.tgs[0])
        
        self.step.genStep('Disable default nat and enable switch "NAT All Inbound" and "NAT All Outbound".')
        self.nat.menu.select()
        time.sleep(5)
        self.nat.be.icon(attr=self.natel['icon adv_btn'], section=self.ctn_sec).click(1)
        self.nat.tb.set(row=new_pri, value={self.natel['table nat_type']:'no-nat'})
        self.nat.be.checkbox(ui_name=self.natel['checkbox nat_inbound'], axes='following-sibling').set(True)
        self.nat.be.checkbox(ui_name=self.natel['checkbox nat_outbound'], axes='following-sibling').set(True)
        self.nat.applyAndVerifyMsg()
        
        self.step.genStep('Generate pings flows between tgb to tga.')
        pinging(self.tgs[1], self.tgs[0])
        time.sleep(5)
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep('Switch to monitor flow page.')
        self.cfs.menu.select()
        time.sleep(5)
        
        self.__verifyFlowIsNated([['0', 'source-nat', 'inbound'], ['0', 'source-nat', 'outbound']])
        
    def tearDown(self):
        try:
            self.step.genStep('Clear the ping flow.')
            pingAbort(self.tgs[1])
            pingAbort(self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.step.genStep('Restore the nat setting.')
            self.nat.menu.select()
            self.nat.be.checkbox(ui_name=self.natel['checkbox nat_inbound'], axes='following-sibling').set(False)
            self.nat.be.checkbox(ui_name=self.natel['checkbox nat_outbound'], axes='following-sibling').set(False)
            self.nat.be.icon(attr=self.natel['icon adv_btn'], section=self.ctn_sec).click(1)
            self.nat.tb.delete()
            self.nat.applyAndVerifyMsg()
            self.step.genStep('Restore route policy setting.')
            # self.rt.menu.select()
            # self.rt.tb.delete()
            # self.rt.be.button(ui_name=self.rt.el['button def_apply']).click()
            # self.rt.waitWaitingDialogInvisiable()
            appliancePostByIndex(RestURL.ROUTE_MAPS, self.org_rules, 'a')
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Disable NAT policy.')
            spsession = ApplianceSession(ApMgmGlobals.getAppliance())
            disableNATPolicy(spsession, self.new_pri)
            spsession.close()
            Sel().quit()
