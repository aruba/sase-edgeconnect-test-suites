import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.licensetab,
    pytest.mark.test_licensetab_refresh
]
class TestLicensetabRefresh(unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" button.
    author: zzhou
    """
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.report = Licensestab()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.app1 = ApMgmGlobals.getAppliance()
        self.app2 = ApMgmGlobals.getOtherAppliance()
        
    def getRest(self):
        #Hook the 'getRest' method for getting data from Rest API.
        rest1 = applianceGet(self.report.rest, other_app='no')
        #rest1['saas'] = applianceGet(RestURL.CLOUD_APPLICATIONS_CONFIG, other_app='no')['enable']
        rest2 = applianceGet(self.report.rest, other_app='yes')
        #rest2['saas'] = applianceGet(RestURL.CLOUD_APPLICATIONS_CONFIG, other_app='yes')['enable']
        rest_config = [[self.app1['name'].upper(),rest1],[self.app2['name'].upper(),rest2]]
        self.ap_rst = self.report.parseNeConfig(rest_config)
        
    def getUIReport(self):
        #Hook the 'getUIReport' method for getting data from UI report.
        self.ui_rep = self.report.tb.data(columns=[self.report.el['table edit'],self.report.el['table saas']], included=False)

    def test_LicensetabRefresh(self):
        self.step.genStep('Sleep 2 minutes and verify the refresh message.')
        time.sleep(120)
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '2 mins')
        #Click on "Refresh" button
        self.step.genStep('Click on "Refresh" button and verify the refresh message.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '')
        
        time.sleep(2)
        #Verify the UI report data is consistent with rest Data.
        self.step.genStep('Verify the UI report data is consistent with Rest data.')
        self.getUIReport()
        self.getRest()
        ui_rep_orig = self.ui_rep
        self.step.genInfo('GMS UI report data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
