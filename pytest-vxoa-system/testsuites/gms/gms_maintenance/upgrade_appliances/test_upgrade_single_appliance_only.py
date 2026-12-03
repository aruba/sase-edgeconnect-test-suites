import pytest
from api.common.gms_dependency import *
import random,time
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.upgradeappliances,
    pytest.mark.test_upgrade_single_appliance_only
]
class TestSingleApplianceUpgradeOnly(unittest.TestCase):
    """
    Verify the Upgrade of a single appliances using 'Upgrade Appliances' with 'Install only (upgrade will occur on next reboot)' option.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        tree = DynaTree()
        appname = tree.getAppliances()
        tree.select(appname[random.randint(0,len(appname)-1)])

    def test_singleApplianceUpgradeOnly(self):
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
        app_table = upgrade_app.app_tb.data()
        
        self.step.genStep("Verify the new image(%s) is in the 'Select VXOA Image' table." % latest_image)
        image_table = upgrade_app.tb.data(columns=upgrade_app.el['table img_name'])
        self.step.genInfo("The 'Select VXOA Image' table content: %s" % image_table)
        assert_true([latest_image] in image_table)
        
        self.step.genStep("Switch '%s' mode." % upgrade_app.el['radiobutton install_only'])
        upgrade_app.be.radiobutton(ui_name=upgrade_app.el['radiobutton install_only'],
                                   axes='preceding-sibling', section = 'Upgrade Options').set(True)
        
        self.step.genStep("Select the new image(%s)." % latest_image)
        upgrade_app.be.inputbox(ui_name = upgrade_app.el['inputbox search']).set(latest_image)
        upgrade_app.tb.select(row=latest_image)
        
        app_ch_data = app_table[0][1]
        app_new = app_ch_data.split("],")
        midata = [x for x in app_new if 'Current' in x][0]
        app_status = re.findall(r'[0-9._]+', midata)[1]
        
        self.step.genStep("Click the '%s' button." % upgrade_app.el['button upgrade'])
        upgrade_app.be.button(ui_name=upgrade_app.el['button upgrade']).click(1)
        
        self.step.genInfo("Wait for upgrading...")
        assert_true(upgrade_app.wait_for_upgrading(self.drive_data["upgrade_status"][0],time_out=40,checktimes=30))

        self.step.genStep("Close the 'Upgrade Appliances' dialog and reopen again")
        upgrade_app.be.button(ui_name=upgrade_app.el['button close']).click(1)
        menu.open(menu.el['link administration'],menu.el['link mtn_upgrade_app'])

        self.step.genStep("Verify current and next partitions")
        
        mi_new = upgrade_app.app_tb.data()[0][1]
        app_new = mi_new.split("],")
        midata = [x for x in app_new if 'Current' in x][0]
        app_status_new = re.findall(r'[0-9._]+', midata)[1]
        
        next_new = [x for x in app_new if 'Next Boot' in x][0]
        app_next_new = re.findall(r'[0-9._]+', next_new)[1]
        
        assert_equal(app_status, app_status_new)
        assert_equal(app_status, app_next_new)
                
        self.step.genStep("Delete the Image(%s)." % latest_image)
        upgrade_app.be.inputbox(ui_name = upgrade_app.el['inputbox search']).set(latest_image)
        upgrade_app.tb.delete(row=latest_image)
        upgrade_app.be.button(ui_name=upgrade_app.el['button del_confirm_yes']).click(1)
        
        self.step.genStep("Verify the image(%s) is not in the 'Select VXOA Image' table." % latest_image)
        upgrade_app.be.inputbox(ui_name = upgrade_app.el['inputbox search']).set('')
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
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
