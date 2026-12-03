import pytest
from api.common.gms_dependency import *
import random,time
import session
import UpgradeAppliance
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.upgradeappliances,
    pytest.mark.test_upgrade_multiple_appliances,
    pytest.mark.sanity_test
]
class TestMultipleAppliancesUpgradeReboot(unittest.TestCase):
    """
    Verify the Upgrade of multiple appliances using 'Upgrade Appliances' with 'Install and reboot' option.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        tree = DynaTree()
        appname = tree.getAppliances()
        tree.select(self.drive_data["root_node"][0])
        self.spsessions = [ApplianceSession(x) for x in GmsTestGlobals.getTestbed().SPs()]
        self.orig_version = ApMgmGlobals.getApVer()
        self.tb = GmsTestGlobals.getTestbed().name

    def test_multipleAppliancesUpgradeReboot(self):
        self.step.genStep("copy the lastest appliance image from image-server to GMS.")
        a_version = applianceGet(RestURL.SOFTWARE_VERSIONS, 'no')
        b_version = applianceGet(RestURL.SOFTWARE_VERSIONS, 'yes')
        cur_version = [a_version[0]['build_version'],a_version[1]['build_version'],b_version[0]['build_version'],b_version[1]['build_version']]
        upgrade_app = UpgradeAppliances()
        latestimage = upgrade_app.get_latest_image(current=cur_version)
        latest_image = 'image-%s.img' % latestimage
        
        self.step.genStep("Click 'Upgrade Appliances' link in Maintenance menu.")
        menu = Menu()
        menu.open(menu.el['link administration'],menu.el['link mtn_upgrade_app'])
        time.sleep(10)
        
        self.step.genStep("Verify the new image(%s) is in the 'Select VXOA Image' table." % latest_image)
        image_table = upgrade_app.tb.data(columns=upgrade_app.el['table img_name'])
        self.step.genInfo("The 'Select VXOA Image' table content: %s" % image_table)
        assert_true([latest_image] in image_table)

        self.step.genStep("Switch '%s' mode." % upgrade_app.el['radiobutton install_reboot'])
        upgrade_app.be.radiobutton(ui_name=upgrade_app.el['radiobutton install_reboot']).set()
        
        self.step.genStep("Select the new image(%s)." % latest_image)
        upgrade_app.be.inputbox(ui_name = upgrade_app.el['inputbox search'],section = upgrade_app.be.icon(attr=upgrade_app.el['icon imageoption'])).set(latest_image)
        upgrade_app.tb.select(row=latest_image)
        app_version = upgrade_app.tb.data()[0][2]
        
        self.step.genStep("Click the '%s' button." % self.drive_data["upgrade_buttons"][0])
        upgrade_app.be.button(ui_name=upgrade_app.el['button upgrade']).click(1)
    
        self.step.genInfo("Wait for upgrading...")
        assert_true(upgrade_app.wait_for_upgrading(self.drive_data["upgrade_status"][0],time_out=50,checktimes=30))
    
        time.sleep(100)
        
        self.step.genStep("Close the 'Upgrade Appliances' dialog and reopen again")
        upgrade_app.be.button(ui_name=upgrade_app.el['button close']).click(1)
        menu.open(menu.el['link administration'],menu.el['link mtn_upgrade_app'])
        time.sleep(5)
        
        self.step.genStep("Verify current and next partitions")
        mi_new = upgrade_app.app_tb.data()[0][1]
        app_new = mi_new.split("],")
        midata = [x for x in app_new if 'Current' in x][0]
        app_status_new = re.findall(r'[0-9._]+', midata)[1]
        
        next_new = [x for x in app_new if 'Next Boot' in x][0]
        app_next_new = re.findall(r'[0-9._]+', next_new)[1]
        
        assert_equal(app_version, app_status_new)
        assert_equal(app_version, app_next_new)

        mi_two = upgrade_app.app_tb.data()[1][1]
        app_two = mi_two.split("],")
        ch_data = [x for x in app_two if 'Current' in x][0]
        app_two_statusnew = re.findall(r'[0-9._]+', ch_data)[1]
        
        next_two_new = [x for x in app_two if 'Next Boot' in x][0]
        app_next_two_new = re.findall(r'[0-9._]+', next_two_new)[1]
        
        assert_equal(app_version, app_two_statusnew)
        assert_equal(app_version,  app_next_two_new)

        self.step.genStep("Delete the Image(%s)." % latest_image)
        upgrade_app.be.inputbox(ui_name = upgrade_app.el['inputbox search'],section = upgrade_app.be.icon(attr=upgrade_app.el['icon imageoption'])).set(latest_image)
        upgrade_app.tb.delete(row=latest_image)
        upgrade_app.be.button(ui_name=upgrade_app.el['button del_confirm_yes']).click(1)
        
        self.step.genStep("Verify the image(%s) is not in the 'Select VXOA Image' table." % latest_image)
        upgrade_app.be.inputbox(ui_name = upgrade_app.el['inputbox search'],section = upgrade_app.be.icon(attr=upgrade_app.el['icon imageoption'])).set('')
        image_table = upgrade_app.tb.data(columns=upgrade_app.el['table img_name'])
        self.step.genInfo("The 'Select VXOA Image' table content: %s" % image_table)
        if image_table == []:
            assert_true(True)
        else:
            assert_true([latest_image] not in image_table)
        
        self.step.genStep("Close the 'Upgrade Appliances' dialog.")
        upgrade_app.be.button(ui_name=upgrade_app.el['button close']).click(1)

    def tearDown(self):
        try:
            self.step.genInfo("judge the appliance is boot up")
            session.waitForAppliancesToReboot(self.spsessions,unreachableTimeout=10)
            self.step.genStep('Restore all appliances to the latest version.')
            UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])
            list(map(lambda x: x.close(), self.spsessions))
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
