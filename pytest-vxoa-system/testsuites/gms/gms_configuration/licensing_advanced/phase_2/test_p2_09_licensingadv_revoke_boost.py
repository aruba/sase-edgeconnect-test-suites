import pytest
from api.common.gms_apmgm_dependency import *
import session

pytestmark = [
    pytest.mark.licensing_advanced,
    pytest.mark.test_p2_09_licensingadv_revoke_boost
]
class TestP209LicensingAdvRevokeBoost(unittest.TestCase):
    """
    GMS-10444 Revoke an EC License from Orchestrator (Appliance has EC Base & Boost)
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        
    def test_P209LicensingAdvRevokeBoost(self):
        self.step.genStep('Grant appliance B and configure EC License')
        apps_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
        spa = ApMgmGlobals.getApplianceByIndex('B')
        self.spa_nepk = [x for x in apps_rest if x['hostName'] == spa['name'].upper()][0]['id']
        postGmsRestSession(GmsRestURL.LICENSE_PORTAL_APPLIANCE_GRANT_NEPK % self.spa_nepk, {})
        postGmsRestSession(GmsRestURL.LICENSE_PORTAL_EC_NEPK % self.spa_nepk, {"license":{"plus":{"enable":False},"boost":{"enable":True,"bandwidth":200000}}})
        time.sleep(120)
        self.step.genStep('Open Orch License tab')
        menu = MenuGms()
        lictab = LicensestabGms()
        menu.open(lictab.menu_nav[0],lictab.menu_nav[1])
        self.step.genStep('Verify license table data before revoke')
        lictab.be.button(ui_name=lictab.el['button def_refresh'], ignore_hidden=True).click(5)
        act_table = lictab.tb.data(columns=[lictab.el['table hostname'],lictab.el['table model'],lictab.el['table base'],lictab.el['table plus'],lictab.el['table boost'],lictab.el['table saas']])
        exp_entry = [spa['name'].upper(), 'EC-V', 'Yes', '', '200.0 Mbps', 'No']
        assert_true(exp_entry in act_table)
        self.step.genStep('Click Edit icon for appliance B')
        row = act_table.index(exp_entry) + 1
        lictab.tb.select(row=row, column=lictab.el['table edit'], click=1)
        self.step.genStep('Select Revoke and apply')
        lictab.be.radiobutton(ui_name=lictab.el['radiobutton revoke'], section=lictab.el['section config_ec'], num=2).set(True)
        lictab.be.button(ui_name=lictab.el['button apply'], section=lictab.el['section config_ec']).click(30)
        portal = PortalRest()
        self.step.genStep('Get portal license usage')
        usage = portal.getLicenseUsage(self.drive_data['account'][0])
        self.step.genInfo('License Usage: %s' % usage)
        self.step.genStep('Verify license table data after revoke')
        lictab.be.button(ui_name=lictab.el['button def_refresh'], ignore_hidden=True).click(5)
        act_table = lictab.tb.data(columns=[lictab.el['table hostname'],lictab.el['table model'],lictab.el['table base'],lictab.el['table plus'],lictab.el['table boost'],lictab.el['table saas']])
        exp_entry = [spa['name'].upper(), 'EC-V', 'Not approved', '', '', 'No']
        assert_true(exp_entry in act_table)
        self.step.genStep('Remove .token file and reboot the appliance')
        spa_sess = ApplianceSession(spa)
        applianceCliToShell(spa_sess)
        spa_sess.execute('rm -f /var/opt/tms/.token')
        spa_sess.execute('reboot')
        session.waitForAppliancesToReboot([spa_sess])
        spa_sess.close()
        self.step.genStep('Login appliance')
        LogoutGms().logout()
        time.sleep(90)
        assert_true(LoginAp(spa).login())
        lic = AdminLicenseAp()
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
        alarm = MonAlarmAp()
        data = alarm.tb.data(columns=[alarm.el['table severity'],alarm.el['table description']])
        assert_true(self.drive_data['alarm_no_approved'] in data)
        assert_true(self.drive_data['alarm_no_lease_no_approved'] in data)
        assert_true(self.drive_data['alarm_no_granted'] in data)
        
    def tearDown(self):
        try:
            postGmsRestSession(GmsRestURL.LICENSE_PORTAL_APPLIANCE_GRANT_NEPK % self.spa_nepk, {})
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
