import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.licensing_advanced,
    pytest.mark.test_p1_04_licensingadv_approve_ec
]
class TestP104LicensingAdvApproveEC(unittest.TestCase):
    """
    GMS-10416 Verify license view after approving ECV from Orch
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.spa = ApMgmGlobals.getApplianceByIndex('A')
        
    def test_P104LicensingAdvApproveEC(self):
        self.step.genStep('Approve EC from Discovered Appliances tab')
        menu_gms = MenuGms()
        da = DiscoveredAppliancesGms()
        menu_gms.open(da.menu_nav[0],da.menu_nav[1])
        da.be.button(ui_name=da.el['button def_refresh'],ignore_hidden=True).click(2)
        da.be.wait(300).until(da.be.ec.element_to_be_clickable(da.be.button(ui_name=da.el['button def_refresh'],ignore_hidden=True).xpath))
        da.tb.select(row=self.spa['name'].upper(), column=da.el['table approve'], click=10)
        cw = ConfigurationWizardGms()
        cw.be.wait(300).until(cw.be.ec.invisibility_of_element_located(cw.be.icon(attr=cw.el['icon loading'],comment='Loading Icon').xpath))
        cw_section = cw.be.icon(attr=cw.el_appliance['icon whole_page'],ignore_hidden=True).xpath
        cw.be.inputbox(ui_name=cw.el_appliance['inputbox def_pwd'],section=cw_section,ignore_hidden=True,num=2).set(self.spa['password'])
        cw.be.inputbox(ui_name=cw.el_appliance['inputbox def_conf_pwd'],section=cw_section,ignore_hidden=True,num=3).set(self.spa['password'])
        for i in range(3):
            cw.be.link(ui_name=cw.el_appliance['link next'], section=cw_section).click(1)
        cw.be.checkbox(ui_name=cw.el_overlay['checkbox def_default'], section=cw_section).set(False)
        cw.be.link(ui_name=cw.el_appliance['link apply'], section=cw_section).click(1)
        time.sleep(30)
        cw.be.button(ui_name=cw.el_close['button close'], section=cw_section).click(1)
        portal = PortalRest()
        self.step.genStep('Get portal license usage')
        usage = portal.getLicenseUsage(self.drive_data['account'][0])
        self.step.genInfo('License Usage: %s' % usage)
        self.step.genStep('Verify table data in Orch License tab')
        lictab = LicensestabGms()
        menu_gms.open(lictab.menu_nav[0],lictab.menu_nav[1])
        act_table = lictab.tb.data(columns=[lictab.el['table hostname'],lictab.el['table model'],lictab.el['table base'],lictab.el['table plus'],lictab.el['table boost'],lictab.el['table saas']])
        exp_table = [[self.spa['name'].upper(), 'EC-V', 'Yes', '', '', 'No']]
        assert_equal(act_table, exp_table)
        self.step.genStep('Verify EC info in Orch License tab')
        used_ec = lictab.be.icon(attr=lictab.el['icon used_ec']).text
        total_ec = lictab.be.icon(attr=lictab.el['icon total_ec']).text
        used_plus = lictab.be.icon(attr=lictab.el['icon used_plus']).text
        total_plus = lictab.be.icon(attr=lictab.el['icon total_plus']).text
        used_boost = lictab.be.icon(attr=lictab.el['icon used_boost']).text
        total_boost = lictab.be.icon(attr=lictab.el['icon total_boost']).text
        assert_equal('1', used_ec)
        assert_equal('0', total_ec)
        assert_equal('0', used_plus)
        assert_equal('0', total_plus)
        assert_equal('0.0 Kbps', used_boost)
        assert_equal('0.0 Kbps', total_boost)
        self.step.genStep('Login EC WebUI')
        LogoutGms().logout()
        LoginAp().login()
        lic = AdminLicenseAp()
        self.step.genStep('Verify License')
        lic_text = lic.be.icon(attr=lic.el['icon license_text'], ignore_hidden=True).text
        assert_equal(lic.el['text ec_licensed'], lic_text)
        self.step.genStep('Verify EdgeConnect Base')
        ec_base = lic.be.icon(attr=lic.el['icon ec_base_text'], ignore_hidden=True).text
        assert_equal(lic.el['text ec_base_yes'], ec_base)
        self.step.genStep('Verify Lease')
        lease = lic.be.icon(attr=lic.el['icon lease_text'], ignore_hidden=True).text
        (expires, renew) = lease.split(',')
        date1 = expires.split(': ')[1]
        date2 = renew.split(': ')[1]
        assert_not_equal(date1, date2)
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
        assert_false([x for x in data if 'Critical' in x])
        
    def tearDown(self):
        try:
            discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
            spa_rest = [x for x in discovered if x['applianceInfo']['hostname'] == self.spa['name'].upper()]
            if spa_rest:
                group_id = [x for x in getGmsRestSession(GmsRestURL.GMS_GROUP) if x['subType'] == 3][0]['id']
                postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % spa_rest[0]['id'], {'id': group_id})
                time.sleep(60)
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
