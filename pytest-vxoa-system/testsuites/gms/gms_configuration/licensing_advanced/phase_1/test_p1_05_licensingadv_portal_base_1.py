import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.licensing_advanced,
    pytest.mark.test_p1_05_licensingadv_portal_base_1
]
class TestP105LicensingAdvPortalBase1(unittest.TestCase):
    """
    GMS-10417 Verify license view after changing Base License to -1 in Portal
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.spa = ApMgmGlobals.getApplianceByIndex('A')
        
    def test_P105LicensingAdvPortalBase1(self):
        self.step.genStep('Change Base License to -1 in Portal')
        self.portal = portal =  PortalRest()
        self.portal.modifyAccount(self.drive_data['account'][0], {'licenses':{'fx':{'enable':True,'base':-1}}})
        time.sleep(30)
        self.step.genStep('Get portal license usage')
        usage = portal.getLicenseUsage(self.drive_data['account'][0])
        self.step.genInfo('License Usage: %s' % usage)
        self.step.genStep('Verify the total base in Orch License tab changes to -1')
        menu_gms = MenuGms()
        lictab = LicensestabGms()
        menu_gms.open(lictab.menu_nav[0],lictab.menu_nav[1])
        time.sleep(5)
        total_ec = lictab.be.icon(attr=lictab.el['icon total_ec']).text
        assert_equal('-1', total_ec)
        self.step.genStep('Orch Logout')
        LogoutGms().logout()
        self.step.genStep('Remove .token file from appliance')
        sess = ApplianceSession(self.spa)
        applianceCliToShell(sess)
        sess.execute('rm -f /var/opt/tms/.token')
        sess.execute('reboot')
        session.waitForAppliancesToReboot([sess])
        sess.close()
        time.sleep(90)
        self.step.genStep('Get portal license usage')
        usage = portal.getLicenseUsage(self.drive_data['account'][0])
        self.step.genInfo('License Usage: %s' % usage)
        self.step.genStep('Appliance Login')
        LoginAp().login()
        lic = AdminLicenseAp()
        self.step.genStep('Verify License')
        lic_text = lic.be.icon(attr=lic.el['icon license_text'], ignore_hidden=True).text
        assert_equal(lic.el['text no_lic_no_input'], lic_text)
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
        alarm = MonAlarmAp()
        data = alarm.tb.data(columns=[alarm.el['table severity'],alarm.el['table description']])
        assert_true(self.drive_data['alarm_no_lease_no_base'] in data)
        assert_true(self.drive_data['alarm_no_granted'] in data)
        
    def tearDown(self):
        try:
            self.portal.modifyAccount(self.drive_data['account'][0], {'licenses':{'fx':{'enable':True,'base':0}}})
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
