import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsnmp,
    pytest.mark.TestTGSNMPApplySettings,
    pytest.mark.sanity_test
]
class TestTGSNMPApplySettings(unittest.TestCase):
    """
    Verify the function of applying SNMP settings to appliances
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["vxoa_admin_snmp"].items()) + list(self.tg.be.el["gms_main_menu"].items()) + list(self.tg.be.el["gms_tree"].items()))
        Menu().open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        self.tree = DynaTree()
        self.spa = ApMgmGlobals.getAppliance()
        self.spb = ApMgmGlobals.getOtherAppliance()
        self.spsession = session.Appliance_Shell(self.spa)
        
    @property
    def __enableSNMP(self):
        return self.tg.be.checkbox(ui_name=self.els["checkbox enable_snmp"], ignore_hidden=True)
    
    @property
    def __enableSNMPTraps(self):
        return self.tg.be.checkbox(ui_name=self.els["checkbox enable_snmp_traps"], ignore_hidden=True)
    
    @property
    def __dtComm(self):
        return self.tg.be.inputbox(ui_name=self.els["inputbox default_trap_community"], ignore_hidden=True)
    
    @property
    def __enableSNMPV1(self):
        return self.tg.be.checkbox(ui_name=self.els["checkbox enable_snmp_v1_v2"], ignore_hidden=True)
    
    @property
    def __roComm(self):
        return self.tg.be.inputbox(ui_name=self.els["inputbox read_only_community"], ignore_hidden=True)
        
    
    def __verifyByRestAPI(self, sp, other_app='no'):
        self.step.genStep("Verify settings that applied are consistent with appliance '%s' data got by Rest API" % sp)
        rest_data = self.tg.parseSNMPRest(applianceGet(RestURL.SNMP, other_app))
        self.step.genInfo("Data got by Rest API: %s" % rest_data)
        assert_equal(rest_data['Enable SNMP'], self.__enableSNMP.value)
        assert_equal(rest_data['Enable SNMP Traps'], self.__enableSNMPTraps.value)
        assert_equal(rest_data['Default Trap Community'], self.__dtComm.value)
        
        assert_equal(rest_data['Enable SNMP V1/V2'], self.__enableSNMPV1.value)
        assert_equal(rest_data['Read-Only Community'], self.__roComm.value)
    
        assert_true(assertRecordsEqual(selColumns(rest_data['SNMP V3'], [0,1,3]), self.snmp_v3_tb.data([self.els['table v3_username'], self.els['table v3_auth_type'], self.els['table v3_pri_type']])))
        assert_true(assertRecordsEqual(selColumns(rest_data['Trap Receivers'], [0,2,3]), self.trap_rece_tb.data([self.els['table tr_host'], self.els['table tr_version'], self.els['table tr_enabled']])))
    
    def __applyTGSettings(self, temp_group, sps):
        self.step.genStep("Apply template group '%s' settings to %s" % (temp_group, sps))
        for sp in sps:
            self.tree.select(sp["mgmt_addr"] + " (" + sp["name"].upper() + ")")
        self.tg.switchTempGroup(temp_group)
        results = self.tg.applyTemp([self.els["text snmp"]])
        for sp in sps:
            assert_equal(self.els["text apply_template_success_msg"], results[sp["name"].upper()][self.els["text snmp"]])
        self.tree.disselect(self.els["link tree_root"])
    
    def test_TGSNMPApplySettings(self):
        self.temp = genRandomChar("alphabet", 8)
        self.is_def_tg_applied = False
        self.step.genStep("Create a new template group '%s'" % self.temp)
        self.tg.addTempGroup(self.temp)
        self.step.genStep("Make some changes to it and click Save")
        self.tg.switchTempGroup(self.temp)
        self.tg.switchTemplate(self.els["text snmp"])
        time.sleep(2)
        self.snmp_v3_tb = self.tg.tb(table=self.tg.be.icon(attr=self.els['icon v3_table_icon'],ignore_hidden=True).xpath)
        self.trap_rece_tb = self.tg.tb(table=self.tg.be.icon(attr=self.els['icon trap_table_icon'],ignore_hidden=True).xpath)
        
        self.__enableSNMP.set(True)
        self.__enableSNMPTraps.set(True)
        self.__dtComm.set(genRandomChar("alphabet", 8))
        self.__enableSNMPV1.set(True)
        self.__roComm.set(genRandomChar("alphabet", 8))
        
        self.tg.be.icon(attr=self.els['icon add_section'],ignore_hidden=True).click(1)
        self.trap_rece_tb.set(value={self.els['table tr_host']:genIpAddr(1)[0]})
        
        self.tg.be.button(ui_name=self.els["button save"]).click(1)
        self.tg.waitWaitingDialogInvisiable()
        
        self.__applyTGSettings(self.temp, [self.spa])
        self.__verifyByRestAPI(self.spa)
        
        self.__applyTGSettings(self.temp, [self.spb])
        self.__verifyByRestAPI(self.spb, 'yes')
        
        self.__applyTGSettings(self.els["default_temp_group"], [self.spa, self.spb])
        self.__verifyByRestAPI(self.spa)
        self.__verifyByRestAPI(self.spb, 'yes')
        self.is_def_tg_applied = True
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            if self.is_def_tg_applied == False: self.__applyTGSettings(self.els["default_temp_group"])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            self.spsession.close()
