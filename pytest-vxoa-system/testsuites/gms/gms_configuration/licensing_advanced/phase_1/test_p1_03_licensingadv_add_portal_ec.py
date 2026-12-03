import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.licensing_advanced,
    pytest.mark.test_p1_03_licensingadv_add_portal_ec
]
class TestP103LicensingAdvAddPortalEC(unittest.TestCase):
    """
    GMS-10415 Verify license view after add EC license but not approved 
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_P103LicensingAdvAddPortalEC(self):
        self.step.genStep('Add EC license in Portal')
        exp_dt = int(time.time()/60/60/24+30)*60*60*24*1000
        portal = PortalRest()
        portal.modifyAccount(self.drive_data['account'][0], {'licenses':{'fx':{'enable':True,'base':0,'expire':exp_dt}}})
        time.sleep(120)
        lic = AdminLicense()
        self.step.genStep('Verify License')
        lic_text = lic.be.icon(attr=lic.el['icon license_text'], ignore_hidden=True).text
        assert_equal(lic.el['text no_lic_no_approval'], lic_text)
        self.step.genStep('Verify EdgeConnect Base')
        ec_base = lic.be.icon(attr=lic.el['icon ec_base_text'], ignore_hidden=True).text
        assert_equal(lic.el['text no_ec_lic'], ec_base)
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
        self.step.genStep('Verify EdgeConnect Boost')
        assert_false(lic.be.checkbox(ui_name=lic.el['checkbox ec_boost'], section=lic.el['text def_registration'], ignore_hidden=True).value)
        self.step.genStep('Verify EdgeConnect Type')
        assert_equal('Base',lic.be.select(ui_name=lic.el['select ec_type'], section=lic.el['text def_registration'], ignore_hidden=True).value)
        self.step.genStep('Verify Contact')
        contact = lic.be.icon(attr=lic.el['icon contact_text'], ignore_hidden=True).text
        assert_equal(self.drive_data['email'][0], contact)
        self.step.genStep('Verify Account Type')
        account_type = lic.be.icon(attr=lic.el['icon account_type'], ignore_hidden=True).text
        assert_equal('EC', account_type)
        self.step.genStep('Verify Alarms')
        alarm = MonAlarm()
        data = alarm.tb.data(columns=[alarm.el['table severity'],alarm.el['table description']])
        assert_true(self.drive_data['alarm_no_approved'] in data)
        assert_true(self.drive_data['alarm_no_lease'] in data)
        assert_true(self.drive_data['alarm_no_granted'] in data)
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
