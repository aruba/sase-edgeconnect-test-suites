import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.TestAccessListsSaPermit
]
class TestAccessListsSaPermit(unittest.TestCase):
    """
    sel-1247:Verify function "Set Action - Permit" works well for flows.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.acl = Acl()
        self.acl_name = genRandomChar("alphabet", 8)
        tgs_info = createAllTgInfos()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tga = tgs_info[0]
        self.tgb = tgs_info[1]
        self.pri_10 = self.drive_data['priority'][0]
        self.pri_def = self.drive_data['priority'][1]
    
    def test_AccessListsSaPermit(self):
        self.step.genStep("Add a new ACL.")
        self.acl.be.button(ui_name=self.acl.el["button def_add_acl"]).click(1)
        self.acl.be.inputbox(ui_name=self.acl.el["inputbox acl_name"], ignore_hidden=True).set(self.acl_name)
        self.acl.be.button(ui_name=self.acl.el["button add"]).click(1)
        self.step.genStep("Add an ACL rule by configuring Port with 21 and Permit with option permit.")
        self.acl.be.button(ui_name=self.acl.el["button def_add_entry"]).click()
        self.acl.tb.set(value={self.acl.el["table hdr_match_criteria"]:"Protocol tcp, Port 21", self.acl.el["table hdr_permit"]:"permit"})
        self.acl.be.button(ui_name=self.acl.el["button def_apply"]).click()
        self.acl.waitWaitingDialogInvisiable()
        
        self.step.genStep("Add a new route policy (priority: 10) using the ACL.")
        self.route = Route()
        self.route.tb.delete()
        self.route.be.button(ui_name=self.route.el["button def_add_entry"]).click(1)
        self.route.tb.set(value={self.route.el['table hdr_prio']: self.pri_10, self.route.el['table hdr_match_criteria']:"ACL %s" % self.acl_name})
        self.route.be.button(ui_name=self.route.el["button def_apply"]).click()
        self.route.waitWaitingDialogInvisiable()
        assert_true(self.route.be.text(ui_name=self.route.el["text successful_msg"]).is_displayed())
        
        self.step.genStep("Add a new qos policy (priority: 10) using the ACL.")
        self.qos = QoS()
        self.qos.tb.delete()
        self.qos.be.button(ui_name=self.qos.el['button def_add_entry']).click(1)
        self.qos.tb.set(value={self.qos.el['table hdr_prio']: self.pri_10, self.qos.el['table hdr_match_criteria']:"ACL %s" % self.acl_name})
        self.qos.be.button(ui_name=self.qos.el["button def_apply"]).click()
        self.qos.waitWaitingDialogInvisiable()
        assert_true(self.qos.be.text(ui_name=self.qos.el["text successful_msg"]).is_displayed())
        
        self.step.genStep("Add a new opt policy (priority: 10) using the ACL.")
        self.opt = Optimization()
        self.opt.tb.delete()
        self.opt.be.button(ui_name=self.opt.el['button def_add_entry']).click(1)
        self.opt.tb.set(value={self.opt.el['table hdr_prio']: self.pri_10, self.opt.el['table hdr_match_criteria']:"ACL %s" % self.acl_name})
        self.opt.be.button(ui_name=self.opt.el["button def_apply"]).click()
        self.opt.waitWaitingDialogInvisiable()
        assert_true(self.opt.be.text(ui_name=self.opt.el["text successful_msg"]).is_displayed())
        
        self.step.genStep("Add a new nat policy (priority: 10) using the ACL.")
        enableDefNATPolicy(self.spsessions[0])
        self.nat = Nat()
        self.natel = dict(list(self.nat.el.items())+list(self.nat.ens.items()))
        self.apply_sec = self.nat.be.icon(attr=self.natel['icon ctn_apply']).xpath
        self.ctn_sec = self.nat.be.icon(attr=self.natel['icon ctn_sec']).xpath
        self.nat.be.icon(attr=self.natel['icon adv_btn'], section=self.ctn_sec).click(1)
        self.nat.tb.delete()
        self.nat.be.button(ui_name=self.natel['button add_rule'], section=self.ctn_sec).click(0.5)
        self.nat.tb.set(value={self.natel['table priority']: self.pri_10, self.natel['table hdr_match_criteria']: "ACL %s" % self.acl_name, self.natel['table nat_type']:'source-nat', self.natel['table nat_direction']:'inbound'})
        self.nat.be.button(ui_name=self.natel['button def_apply']).click()
        self.nat.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify the permit option by sending a matched tcp traffic.")
        cf = CurrentFlows()
        self.step.genStep("Start a matched TCP traffic: 'Port: 21'.")
        sendTrafficsOnPortsByIperf(self.tga, self.tgb, ["21"])
        time.sleep(5)
        self.step.genStep("Get flow details.")
        details = cf.getFlowDetailRest('Ftp')
        self.step.genStep("Stop the flow.")
        abortSendTrafficsByIperf(self.tga, self.tgb)
        self.step.genStep("Verify flow uses the rules which are configured with permit ACL.")
        assert_equal(details['General']['Route']['Priority in Map (ACL)'], '10 (ACL: %s)' % self.pri_10)
        assert_equal(details['General']['Optimization']['Priority in Map (ACL)'], '10 (ACL: %s)' % self.pri_10)
        assert_equal(details['General']['QoS']['Priority in Map (ACL)'], '10 (ACL: %s)' % self.pri_10)
        assert_false('No NAT Information' in details['NAT']['NAT'])
        
        self.step.genStep("Verify the permit option by sending an unmatched tcp traffic.")
        self.step.genStep("Start an unmatched TCP flow: 'Port: 2401'.")
        sendTrafficsOnPortsByIperf(self.tga, self.tgb, ["2401"])
        time.sleep(5)
        self.step.genStep("Get flow details.")
        details = cf.getFlowDetailRest('Cvs')
        self.step.genStep("Stop the flow.")
        abortSendTrafficsByIperf(self.tga, self.tgb)
        self.step.genStep("Verify flow doesn't use the rules because the flow doesn't match the criteria of the ACL.")
        assert_equal(details['General']['Route']['Priority in Map'], self.pri_def)
        assert_equal(details['General']['Optimization']['Priority in Map'], self.pri_def)
        assert_equal(details['General']['QoS']['Priority in Map'], self.pri_def)
        assert_true('No NAT Information' in details['NAT']['NAT'])
        
        self.step.genStep("Set the ACL Permit with option deny.")
        self.acl.menu.select()
        self.acl.tb.set(row=1, value={self.acl.el["table hdr_permit"]:"deny"})
        self.acl.be.button(ui_name=self.acl.el["button def_apply"]).click()
        self.acl.waitWaitingDialogInvisiable()
        cf.menu.select()
        self.step.genStep("Start a matched TCP traffic: 'Port: 21'.")
        sendTrafficsOnPortsByIperf(self.tga, self.tgb, ["21"])
        time.sleep(5)
        self.step.genStep("Get flow details.")
        details = cf.getFlowDetailRest('Ftp')
        self.step.genStep("Stop the flow.")
        abortSendTrafficsByIperf(self.tga, self.tgb)
        self.step.genStep("Verify flow doesn't use the rules because the ACL is configued with deny.")
        assert_equal(details['General']['Route']['Priority in Map'], self.pri_def)
        assert_equal(details['General']['Optimization']['Priority in Map'], self.pri_def)
        assert_equal(details['General']['QoS']['Priority in Map'], self.pri_def)
        assert_true('No NAT Information' in details['NAT']['NAT'])
        
    def tearDown(self):
        try:
            self.step.genStep("Restore everything.")
            abortSendTrafficsByIperf(self.tga, self.tgb)
            clearAllTgInfos([self.tga, self.tgb])
            self.route.menu.select()
            self.route.tb.delete()
            self.route.be.button(ui_name=self.route.el["button def_apply"]).click()
            self.route.waitWaitingDialogInvisiable()
            self.qos.menu.select()
            self.qos.tb.delete()
            self.qos.be.button(ui_name=self.qos.el["button def_apply"]).click()
            self.qos.waitWaitingDialogInvisiable()
            self.opt.menu.select()
            self.opt.tb.delete()
            self.opt.be.button(ui_name=self.route.el["button def_apply"]).click()
            self.opt.waitWaitingDialogInvisiable()
            self.acl.menu.select()
            self.acl.delAllACLs()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            disableNATPolicy(self.spsessions[0], self.pri_10)
            list(map(lambda x: x.close(), self.spsessions))
            Sel().quit()
