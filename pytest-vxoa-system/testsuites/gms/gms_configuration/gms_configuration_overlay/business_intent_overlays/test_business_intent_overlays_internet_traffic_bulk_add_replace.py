import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_internet_traffic_bulk_add_replace
]
class TestBusinessIntentOverlaysInternetTrafficBulkAndReplace(unittest.TestCase):
    """
    GMS-10540 [GMS-Business Intent Overlays]The 'Bulk Add/Replace' button work well in Internet Traffic page
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.sel = Sel()
        self.report = BusinessIntentOverlaysTab()
          
    def test_businessIntentOverlaysInternetTrafficBulkAndReplace(self):
        self.step.genStep('Delete the all exist overlays.')
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(30)

        self.step.genStep('Click the internet traffic')
        self.report.be.icon(attr=self.report.el['icon internet_traffic'], section=self.report.el['text def_internet_traffic']).click()

        self.step.genStep("Click the button  'Add'.")
        self.report.be.button(ui_name=self.report.el['button add'], section=self.report.el['text def_internet_traffic']).click(5)
        ip = (lab_credentials.get('ip_3051') + '/24')
        #ip = "%s/24" % genIpAddr()[0]
        self.report.tb.set(row=1,value={self.report.el['table subnet_mask']:ip})
        self.report.be.button(ui_name=self.report.el['button save']).click(1)
        self.report.waitWaitingDialogInvisiable(10)

        self.report.be.icon(attr=self.report.el['icon internet_traffic'], section=self.report.el['text def_internet_traffic']).click()
        self.report.be.button(ui_name=self.report.el['button bulk_add_replace'], section=self.report.el['text def_internet_traffic']).click(5)
        ip_2 = (lab_credentials.get('ip_3101') + '/24')
        self.report.be.textarea(ui_name=self.report.el['textarea bulk_add_replace']).set(ip_2)
        self.report.be.button(ui_name=self.report.el['button add'], section=self.report.el['text bulk_add_replace_title']).click(1)
        self.report.be.button(ui_name=self.report.el['button save']).click(1)
        self.report.waitWaitingDialogInvisiable(10)

        self.step.genStep("Verify the data has been saved to the rest data.")
        gms_internal_subnets = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS)
        rest_data = gms_internal_subnets["subnets"]
        ui_data = [ip,ip_2]
        assert_equal(rest_data,ui_data)

        self.step.genStep("click the 'x'  to delete the testing data.")
        self.report.be.icon(attr=self.report.el['icon internet_traffic'], section=self.report.el['text def_internet_traffic']).click()
        self.report.tb.delete()
        self.report.be.button(ui_name=self.report.el['button save']).click(1)

        self.step.genStep("Verify the data has been deleted.")
        gms_internal_subnets = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS)
        assert_true(ip not in gms_internal_subnets)

    def tearDown(self):
        try:
            #self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text def_internet_traffic']).click(5)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
