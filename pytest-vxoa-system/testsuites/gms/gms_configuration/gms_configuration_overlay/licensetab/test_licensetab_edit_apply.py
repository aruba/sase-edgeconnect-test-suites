import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.licensetab,
    pytest.mark.test_licensetab_edit_apply
]
class TestLicenseTabEditapply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Licenses tab works well.
    author: llei
    """
    def init(self):
        self.report = Licensestab()
        self.report.vel = self.report.be.el['vxoa_admin_license']
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.new_key = self.drive_data['test_license'][0]
        self.spssession = ApplianceSession(self.app)
        self.orig_lic = [x for x in self.app['init_script'].split('\n') if 'license install' in x][0].strip('\r')

    def config(self):
        self.columns = [self.report.el['table edit'],self.report.el['table saas']]
        lic_input = self.report.be.inputbox(ui_name=self.report.vel['inputbox license_key'], section=self.edit_section)
        lic_input.loc.clear()
        for i in self.new_key:
            lic_input.loc.send_keys(i)
            time.sleep(1)
        time.sleep(30)
        self.conf_settings = [self.app_name, 'VX1000', self.drive_data['test_license_ser'][1], self.drive_data['test_license_start'][1], '']
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)

    def verify(self):
        self.step.genStep("Verify the table data is correct")
        rest1 = applianceGet(self.report.rest, other_app='no')
        self.step.genStep("Verify the new key has been saved in GMS Rest")
        assert_true(rest1["licenseKey"],self.new_key)
        self.app1 = ApMgmGlobals.getAppliance()
        rest_config = [[self.app1['name'].upper(),rest1]]
        self.ap_rst = self.report.parseNeConfig(rest_config)
        self.ui_rep = self.report.tb.data(columns=self.columns,included=False)
        self.step.genInfo('GMS UI report data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(self.ap_rst[0] in self.ui_rep)

    def rebootAppliance(self):
        self.report.be.button(ui_name=self.report.vel['button apply_reboot']).click()
        session.waitForAppliancesToReboot([self.spssession])
        time.sleep(120)
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()

    def tearDown(self):
        try:
            session.waitForAppliancesToReboot([self.spssession])
            time.sleep(60)
            self.spssession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            spsession = ApplianceSession(self.app)
            resp = spsession.execute(self.orig_lic)
            if 'reboot' in resp:
                rebootApp(spsession)
                time.sleep(60)
            spsession.close()

    def test_LicenseTabEditApply(self):
        self.gmsEditApplyTemp()
