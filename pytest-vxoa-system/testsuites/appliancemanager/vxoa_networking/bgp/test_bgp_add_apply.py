import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.bgp,
    pytest.mark.test_bgp_add_apply
]
class TestBgpAddApply(unittest.TestCase):
    """
    Verify add and apply data in 'Configuration - bgp' page.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_BgpAddApply(self):
        self.page = ConfBgp()
        self.right_num = random.randint(1,65535)
        asn = random.randint(1,3999)
        seg = "%s.%s.%s.%s" % (random.randint(1,126), random.randint(1,254), random.randint(1,254),random.randint(1,254))
        self.ip = "%s.%s.%s.%s" % (random.randint(1,126), random.randint(1,254), random.randint(1,254),random.randint(1,254))
        metric = random.randint(1,2147482648)
        as_count = random.randint(0,10)
        self.sps = ApMgmGlobals.getAppliance()
        self.spsessions = ApplianceSession(self.sps)

        self.step.genStep("enable the bgp and set the data")
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        self.page.be.switch(ui_name=self.page.el['switch def_enable'],section=self.el_section).set(True)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_route'],section=self.el_section).set(seg)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_system'],section=self.el_section).set(self.right_num)
        
        self.step.genStep('open the add section and add data into peer ip,')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_add']).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_ip'],section=self.page.el['section p_add']).set(self.ip)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_asn'],section=self.page.el['section p_add'],num=2).set(asn)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_local'],section=self.page.el['section p_add'],num=3).set(metric)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_med'],section=self.page.el['section p_add'],num=4).set(asn)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_as'],section=self.page.el['section p_add'],num=5).set(as_count)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_input_metric'],section=self.page.el['section p_add'],num=6).set(asn)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_keep'],section=self.page.el['section p_add'],num=7).set(asn)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_hold'],section=self.page.el['section p_add'],num=8).set(asn + 1)

        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.el['section p_add']).click(1)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        
        time.sleep(20)
        self.step.genStep("table UI information compare with restapi")
        table_status = self.page.tb.data(columns=[self.page.el['table peer'],self.page.el['table remote'],self.page.el['table type'],self.page.el['table enable_import'],self.page.el['table pass'],self.page.el['table local_pe'],
                                        self.page.el['table med'],self.page.el['table as_pre'],self.page.el['table keep'],self.page.el['table hold']],included = True)
        get_rest = self.page.parseBgpRest()
        self.step.genInfo("get table info :%s and rest info:%s" % (table_status,get_rest))
        assert_equal(sorted(table_status),sorted(get_rest))
        
        self.step.genStep("restapi compare with inputbox values")
        system_num =str(self.page.be.inputbox(ui_name=self.page.el['inputbox def_system']).value)
        route_id = self.page.be.inputbox(ui_name=self.page.el['inputbox def_route'],section=self.el_section).value
        result =[['True',system_num,route_id]]
        app_result = self.page.parseconfigRest()
        self.step.genInfo("get page values:%s, get the rest data:%s" % (result,app_result))
        assert_equal(result,app_result)

    def tearDown(self):
        try:
            self.spsessions.execute("no bgp neighbor %s" % self.ip)
            self.spsessions.execute("bgp disable")
            self.spsessions.execute("bgp router-id 0.0.0.0")
            self.spsessions.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
        
