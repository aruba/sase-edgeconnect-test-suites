import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.test_optpolicy_set_action
]
class TestOptPolicySetAction(FlowsHelpers,unittest.TestCase):
    """
    Verify set configuration on opt-policy page and check with flow restapi results
    author: zzhou  
    """    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = Optimization()
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
                
    def test_optpolicy_set_action(self):
        self.page.delAllRules()
        self.page.be.button(ui_name=self.els['button def_apply']).click(1)
        self.page.waitWaitingDialogInvisiable()
        self.page.be.button(ui_name=self.els['button add_rule']).click(1)
        
        self.step.genStep('set tcp and port on match criteria')
        self.page.tb.set(value = {self.els['table hdr_match_criteria']:'Protocol tcp, Port 221'})
        vxoa_selected =self.page.be.select(section=self.page.tb.select(row=1, column=self.els['table hdr_nm'])['loc']).options
        set_selected = random.choice(vxoa_selected)
        right_set = random.choice([True,False])
        self.page.tb.set(value = {self.els['table hdr_nm']:set_selected})
        self.page.tb.set(value = {self.els["table hdr_ihc"]:right_set})
        self.page.tb.set(value = {self.els["table hdr_pc"]:right_set})
        
        pro_accel = self.page.be.select(section=self.page.tb.select(row=1, column=self.els['table hdr_pa'])['loc']).options
        set_accel = random.choice(pro_accel)
        self.page.tb.set(value = {self.els["table hdr_pa"]:set_accel})
        self.page.be.button(ui_name=self.els['button def_apply']).click(1)
        if right_set == True:
            data_get = 'Yes'
        else:
            data_get = 'No'
        
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsessions[0].execute("system auto-subnet add-local-lan enable")
        self.spsessions[0].execute("system auto-subnet add-local-wan enable")
        self.spsessions[1].execute("system auto-subnet add-local-lan enable")
        self.spsessions[1].execute("system auto-subnet add-local-wan enable")

        self.step.genStep("make tga send tcp traffic to tgb ")
        tgs_info = createAllTgInfos()
        self.tga = tgs_info[0]
        self.tgb = tgs_info[1]
        tcp_port = ['221']
        sendTrafficsOnPortsByIperf(self.tga, self.tgb,tcp_port,protocol='tcp')

        self.step.genStep("check the results with flow")
        result_data = self.getFlowDetailRest(col=17, val='221',other_app='no')
        last_data = result_data['General']['Optimization']['Network Memory'].lower()
        self.step.genInfo("flow detail from rest api: %s" % last_data)
        assert_equal(set_selected,last_data)
        
        ip_com = result_data['General']['Optimization']['Header Compression']
        payload_com = result_data['General']['Optimization']['Payload Compression']
        accel_iscsi = result_data['General']['Optimization']['iSCSI Acceleration Configured']
        accel_cifs = result_data['General']['Optimization']['CIFS Acceleration Configured']
        accel_citrix = result_data['General']['Optimization']['Citrix Acceleration Configured']
        accel_ssl = result_data['General']['Optimization']['SSL Acceleration Configured']
        accel_srdf = result_data['General']['Optimization']['SRDF Acceleration Configured']
        
        if set_accel == 'none':
            exp_iscsi = exp_cifs = exp_citrix = exp_ssl = exp_srdf = 'No'
        if set_accel == 'iscsi':
            exp_iscsi = 'Yes'
        elif set_accel == 'cifs':
            exp_cifs = 'Yes'
        elif set_accel == 'citrix':
            exp_citrix = 'Yes'
        elif set_accel == 'ssl':
            exp_ssl = 'Yes'
        elif set_accel == 'srdf':
            exp_srdf = 'Yes'
            assert_equal(exp_iscsi, accel_iscsi)
            assert_equal(exp_cifs, accel_cifs)
            assert_equal(exp_citrix, accel_citrix)
            assert_equal(exp_ssl, accel_ssl)
            assert_equal(exp_srdf, accel_srdf)

        self.step.genInfo("flow detail from rest api to get protocol Header:%s" % ip_com)
        self.step.genInfo("payload data from rest api :%s" % payload_com)    
        assert_equal(ip_com,data_get)
        assert_equal(payload_com,data_get)
            
    def tearDown(self):
        try:
            self.step.genStep("Stop all the flows and close the ssh session.")
            abortSendTrafficsByIperf(self.tga, self.tgb)
            clearAllTgInfos([self.tga, self.tgb])
            self.spsessions[0].close()
            self.spsessions[1].close()
            self.step.genStep('Restore everything.')
            Sel().refresh()
            self.page.delAllRules()
            self.page.be.button(ui_name=self.els['button def_apply']).click(0.5)
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
