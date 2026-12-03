import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.licensing_advanced,
    pytest.mark.test_p1_02_licensingadv_input_key
]
class TestP102LicensingAdvInputKey(unittest.TestCase):
    """
    GMS-10414 Verify license view after Account & Key input
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_P102LicensingAdvInputKey(self):
        lic = AdminLicense()
        self.step.genStep('Input Account & Key into License page')
        lic.be.inputbox(ui_name=lic.el['inputbox def_account_name'], ignore_hidden=True).set(self.drive_data['account'][0])
        lic.be.inputbox(ui_name=lic.el['inputbox def_account_key'], ignore_hidden=True, num=2).set(self.drive_data['key'][0])
        lic.be.button(ui_name=lic.el['button def_apply']).click(3)
        lic.waitWaitingDialogInvisiable()
        time.sleep(10)
        self.step.genStep('Click refresh button')
        lic.be.button(ui_name=lic.el['button refresh']).click(1)
        lic.waitWaitingDialogInvisiable()
        self.step.genStep('Verify License')
        lic_text = lic.be.icon(attr=lic.el['icon license_text'], ignore_hidden=True).text
        assert_equal(lic.el['text no_lic_no_approval'], lic_text)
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
        assert_true(serial)
        assert_not_equal('000000000000', serial)
        self.step.genStep('Verify Account Name')
        assert_equal(self.drive_data['account'][0], lic.be.inputbox(ui_name=lic.el['inputbox def_account_name'], ignore_hidden=True).value)
        self.step.genStep('Verify Contact')
        contact = lic.be.icon(attr=lic.el['icon contact_text'], ignore_hidden=True).text
        assert_equal(self.drive_data['email'][0], contact)
        self.step.genStep('Verify Account Type')
        account_type = lic.be.icon(attr=lic.el['icon account_type'], ignore_hidden=True).text
        assert_equal('WAN Opt', account_type)
        self.step.genStep('Verify Alarms')
        alarm = MonAlarm()
        data = alarm.tb.data(columns=[alarm.el['table severity'],alarm.el['table description']])
        assert_true(self.drive_data['alarm_no_approved'] in data)
        assert_true(self.drive_data['alarm_no_lease'] in data)
        portal = PortalRest()
        self.step.genStep('Get portal license usage')
        usage = portal.getLicenseUsage(self.drive_data['account'][0])
        self.step.genInfo('License Usage: %s' % usage)
        
    def tearDown(self):
        try:
            appliancePost(RestURL.SPPORTAL_REGISTER, {"account":self.drive_data['account'][0],"accountKey":self.drive_data['key'][0]})
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
