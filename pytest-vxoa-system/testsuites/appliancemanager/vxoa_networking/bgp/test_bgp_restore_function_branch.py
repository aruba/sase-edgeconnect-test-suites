import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.bgp,
    pytest.mark.test_bgp_restore_function_branch
]
class TestBgpRestoreFunctionBranch(unittest.TestCase):
    """
    verify bgp restore function work fine in branch type
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def checkbox_status(self,ch_data):
        return ['1' if x else '0' for x in ch_data]
        
    def test_BgpRestorefunctionBranch(self):
        self.page = ConfBgp()
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        asn = random.randint(1,3999)
        seg = "%s.%s.%s.%s" % (random.randint(1,126), random.randint(1,254), random.randint(1,254),random.randint(1,254))
        self.right_num = random.randint(1,65535)
        metric = random.randint(1,2147482648)
        self.ip = "%s.%s.%s.%s" % (random.randint(1,126), random.randint(1,254), random.randint(1,254),random.randint(1,254))
        self.modify_ip = "%s.%s.%s.%s" % (random.randint(1,126), random.randint(1,254), random.randint(1,254),random.randint(1,254))
        self.sps = ApMgmGlobals.getAppliance()
        self.spsessions = ApplianceSession(self.sps)

        self.step.genStep("enable the bgp and set the data")
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        self.page.be.switch(ui_name=self.page.el['switch def_enable'],section=self.el_section).set(True)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_route'],section=self.el_section).set(seg)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_system']).set(self.right_num)
        
        self.step.genStep('open the add section and add data into peer ip,')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_add']).click(5)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_ip'],section=self.page.el['section p_add']).set(self.ip)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_asn'],section=self.page.el['section p_add'],num=2).set(asn)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_local'],section=self.page.el['section p_add'],num=3).set(asn)
        self.page.be.select(ui_name=self.page.el['select p_type'],section=self.page.el['section p_add']).set(self.drive_data['type'][0])
        
        self.step.genStep("get the original status about checkbox")
        assert_equal(self.page.be.checkbox(ui_name=self.page.el['checkbox p_local_con'],section=self.page.el['section p_add']).value,True)
        assert_equal(self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_subnet'],section=self.page.el['section p_add']).value,True)
        assert_equal(self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_bgp'],section=self.page.el['section p_add']).value,True)
        assert_equal(self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_transit'],section=self.page.el['section p_add']).value,True)
        assert_equal(self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_pe'],section=self.page.el['section p_add']).value,True)
        assert_equal(self.page.be.checkbox(ui_name=self.page.el['checkbox p_remote_bgp'],section=self.page.el['section p_add']).value,True)
        assert_equal(self.page.be.checkbox(ui_name=self.page.el['checkbox p_remote_tran'],section=self.page.el['section p_add']).value,True)
        assert_equal(self.page.be.checkbox(ui_name=self.page.el['checkbox p_local_ospf'],section=self.page.el['section p_add']).value,True)
        assert_equal(self.page.be.checkbox(ui_name=self.page.el['checkbox p_remote_ospf'],section=self.page.el['section p_add']).value,True)

        self.step.genStep("set false about them")
        self.page.be.checkbox(ui_name=self.page.el['checkbox p_local_con'],section=self.page.el['section p_add']).set(False)
        self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_subnet'],section=self.page.el['section p_add']).set(False)
         
        self.step.genStep("verify the status after click restore details")
        self.page.be.link(ui_name=self.page.el['link p_restore'],section=self.page.el['section p_add']).click(1)
        assert_equal(self.page.be.checkbox(ui_name=self.page.el['checkbox p_local_con'],section=self.page.el['section p_add']).value,True)
        assert_equal(self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_subnet'],section=self.page.el['section p_add']).value,True)
        
        self.step.genStep("get the checkbox status about them")
        step_1 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_local_con'],section=self.page.el['section p_add']).value
        step_2 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_subnet'],section=self.page.el['section p_add']).value
        step_3 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_bgp'],section=self.page.el['section p_add']).value
        step_4 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_transit'],section=self.page.el['section p_add']).value
        step_5 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_pe'],section=self.page.el['section p_add']).value
        step_6 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_remote_bgp'],section=self.page.el['section p_add']).value
        step_7 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_remote_tran'],section=self.page.el['section p_add']).value
        step_8 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_local_ospf'],section=self.page.el['section p_add']).value
        step_9=  self.page.be.checkbox(ui_name=self.page.el['checkbox p_remote_ospf'],section=self.page.el['section p_add']).value
        
        
        ch_status=[step_9,step_8,step_7,step_6,step_5,step_4,step_3,step_2,step_1]
        self.step.genInfo("get the UI results:%s" % ch_status)
        result_status= ["".join(self.checkbox_status(ch_status))]

        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.el['section p_add']).click(1)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        
        time.sleep(20)
        self.step.genStep("table UI information compare with restapi")
        table_status = self.page.tb.data(columns=[self.page.el['table peer'],self.page.el['table remote'],self.page.el['table type'],self.page.el['table enable_import'],self.page.el['table pass'],self.page.el['table local_pe'],
                                        self.page.el['table med'],self.page.el['table as_pre'],self.page.el['table keep'],self.page.el['table hold']],included = True)
        get_rest = self.page.parseBgpRest()
        self.step.genInfo("get table info :%s and rest info:%s" % (table_status,get_rest))
        assert_true(assertRecordsEqual(table_status,get_rest))
        
        self.step.genStep("checkbox status compare with restapi")
        ch_app_result = self.page.compareStatus()
        self.step.genInfo("get UI checkbox info :%s and rest info:%s" % (result_status,ch_app_result))
        assert_equal(result_status,ch_app_result)

        self.step.genStep("click edit and modify the checkbox status")
        self.page.tb.select(row=1,column=self.page.el['table edit'],click=1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_ip'],section=self.page.el['section update_nei']).set(self.modify_ip)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_asn'],section=self.page.el['section update_nei'],num=2).set(self.right_num)
        
        change_status = random.choice([True, False])
        self.page.be.checkbox(ui_name=self.page.el['checkbox p_local_con'],section=self.page.el['section update_nei']).set(change_status)
        self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_subnet'],section=self.page.el['section update_nei']).set(change_status)
        self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_bgp'],section=self.page.el['section update_nei']).set(False)
        
        get_1 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_local_con'],section=self.page.el['section update_nei']).value
        get_2 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_subnet'],section=self.page.el['section update_nei']).value
        get_3 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_bgp'],section=self.page.el['section update_nei']).value
        get_4 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_transit'],section=self.page.el['section update_nei']).value
        get_5 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_learn_pe'],section=self.page.el['section update_nei']).value
        get_6 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_remote_bgp'],section=self.page.el['section update_nei']).value
        get_7 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_remote_tran'],section=self.page.el['section update_nei']).value
        get_8 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_local_ospf'],section=self.page.el['section update_nei']).value
        get_9 = self.page.be.checkbox(ui_name=self.page.el['checkbox p_remote_ospf'],section=self.page.el['section update_nei']).value
        
        modify_status = [get_9,get_8,get_7,get_6,get_5,get_4,get_3,get_2,get_1]
        modify_ui_results = ["".join(self.checkbox_status(modify_status))]
        
        self.page.be.button(ui_name=self.page.el['button update'],section=self.page.el['section update_nei']).click(1)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        
        time.sleep(30)
        self.step.genStep("table UI information compare with restapi")
        modify_table_status = self.page.tb.data(columns=[self.page.el['table peer'],self.page.el['table remote'],self.page.el['table type'],self.page.el['table enable_import'],self.page.el['table pass'],self.page.el['table local_pe'],
                                        self.page.el['table med'],self.page.el['table as_pre'],self.page.el['table keep'],self.page.el['table hold']],included = True)
        modify_get_rest = self.page.parseBgpRest()
        self.step.genInfo("get table info :%s and rest info:%s" % (modify_table_status,modify_get_rest))
        assert_true(assertRecordsEqual(modify_table_status,modify_get_rest))
        
        self.step.genStep("checkbox status compare with restapi")
        modify_rest_results = self.page.compareStatus()
        self.step.genInfo("get UI checkbox info :%s and rest info:%s" % (modify_ui_results,modify_rest_results))
        assert_true(assertRecordsEqual(modify_ui_results,modify_rest_results))

    def tearDown(self):
        try:
            self.spsessions.execute("no bgp neighbor %s" % self.ip)
            self.spsessions.execute("no bgp neighbor %s" % self.modify_ip)
            self.spsessions.execute("bgp disable")
            self.spsessions.execute("bgp router-id 0.0.0.0")
            self.spsessions.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
