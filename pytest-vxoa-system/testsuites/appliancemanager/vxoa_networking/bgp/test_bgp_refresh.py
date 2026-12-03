import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.bgp,
    pytest.mark.test_bgp_refresh
]
class TestBgprefresh(unittest.TestCase):
    """
    Verify the refresh button of BGP page
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_Bgprefresh(self):
        self.page = ConfBgp()
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        self.page.be.switch(ui_name=self.page.el['switch def_enable'],section=self.el_section).set(True)
        self.step.genStep('Sleep 2 minutes and verify the refresh message.')
        self.page.be.button(ui_name=self.page.el['button refresh']).click()

        time.sleep(120)
        assert_equal(self.page.be.icon(attr=self.page.el['icon refresh_min_msg']).text, '2 mins')

        self.step.genStep("execute some data into the bgp page")
        self.ip = "%s.%s.%s.%s" % (random.randint(1,126), random.randint(1,254), random.randint(1,254),random.randint(1,254))
        self.sps = ApMgmGlobals.getAppliance()
        self.spsessions = ApplianceSession(self.sps)
        self.spsessions.execute("bgp enable")
        self.spsessions.execute("bgp neighbor %s remote-as 2 Branch" % self.ip)
        
        self.page.be.button(ui_name=self.page.el['button refresh']).click(1)
        table_status = self.page.tb.data(columns=[self.page.el['table peer'],self.page.el['table remote'],self.page.el['table type'],self.page.el['table enable_import'],self.page.el['table pass'],self.page.el['table local_pe'],
                                        self.page.el['table med'],self.page.el['table as_pre'],self.page.el['table keep'],self.page.el['table hold']],included = True)
        get_rest = self.page.parseBgpRest()
        self.step.genInfo("get table info :%s and rest info:%s" % (table_status,get_rest))
        assert_equal(sorted(table_status),sorted(get_rest))
        
    def tearDown(self):
        try:
            self.spsessions.execute("no bgp neighbor %s" % self.ip)
            self.spsessions.execute("bgp disable")
            self.spsessions.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

        
