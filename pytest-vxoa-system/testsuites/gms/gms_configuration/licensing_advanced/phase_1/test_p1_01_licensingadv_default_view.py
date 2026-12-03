import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.licensing_advanced,
    pytest.mark.test_p1_01_licensingadv_default_view
]
class TestP101LicensingAdvDefaultView(unittest.TestCase):
    """
    GMS-10413 Verify the default view of VXOA License page 
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_P101LicensingAdvDefaultView(self):
        lic = AdminLicense()
        self.step.genStep('Verify License')
        lic_text = lic.be.icon(attr=lic.el['icon license_text'], ignore_hidden=True).text
        assert_equal(lic.el['text no_lic_no_input'], lic_text)
        self.step.genStep('Verify Lease')
        lease = lic.be.icon(attr=lic.el['icon lease_text'], ignore_hidden=True).text
        (expires, renew) = lease.split(',')
        date1 = expires.split(': ')[1]
        date2 = renew.split(': ')[1]
        assert_equal(date1, date2)
        self.step.genStep('Verify Model')
        model = lic.be.icon(attr=lic.el['icon model_text'], ignore_hidden=True).text
        assert_equal('EC-V', model)
        self.step.genStep('Verify Serial Number')
        serial = lic.be.icon(attr=lic.el['icon serial_text'], ignore_hidden=True).text
        assert_equal('000000000000', serial)
        self.step.genStep('Verify Account Name')
        assert_false(lic.be.inputbox(ui_name=lic.el['inputbox def_account_name'], ignore_hidden=True).value)
        self.step.genStep('Verify Contact')
        contact = lic.be.icon(attr=lic.el['icon contact_text'], ignore_hidden=True).text
        assert_equal(lic.el['text contact_no_available'], contact)
        self.step.genStep('Verify Account Type')
        account_type = lic.be.icon(attr=lic.el['icon account_type'], ignore_hidden=True).text
        assert_equal(lic.el['text account_type_no_available'], account_type)
        self.step.genStep('Verify Alarms')
        alarm = MonAlarm()
        data = alarm.tb.data(columns=[alarm.el['table severity'],alarm.el['table description']])
        assert_true(self.drive_data['alarm_no_registered'] in data)
        assert_true(self.drive_data['alarm_no_lease'] in data)
        portal = PortalRest()
        self.step.genStep('Get portal license usage')
        usage = portal.getLicenseUsage(self.drive_data['account'][0])
        self.step.genInfo('License Usage: %s' % usage)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
