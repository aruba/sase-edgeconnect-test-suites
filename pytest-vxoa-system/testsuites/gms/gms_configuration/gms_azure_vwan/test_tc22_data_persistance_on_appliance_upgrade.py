import lab_credentials
import pytest
from api.common.gmsrestsession import *
from api.common.gms_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import os
import New_appliancehelper

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_tc10_data_persistance_upgrade_appliance,
    pytest.mark.skip()
]
class TestDataPersistanceOnUpgrade(GmsAzureTemp,RestURL,unittest.TestCase):
        """
        VXOA-56460: upgrade Appliance and verify data persistance,tunnel verification,access vm workload
        author: srajappa
        """

        def test_upgrade_appliance(self):
            self.upgrade_app_image()
            self.step.genStep("Recreate appliance sessions")
            self.spsessions1 = ApplianceSession(self.sps[0])
            self.spsessions2 = ApplianceSession(self.sps[1])
            self.spsessions = [self.spsessions1, self.spsessions2]
            time.sleep(300)
            count = self.verify_vti(self.drive_data["vti_global_pool"][2])
            self.assertEqual(count, 4)
            nbr = self.verify_bgp_state()
            self.assertEqual(nbr, 4)


        def upgrade_app_image(self,image_name=None, wait_time=300, sleep_time=30):
            app_ip = self.sps[0]["mgmt_addr"]
            image_url = self.download_vm_image()
            image_name = image_url.split("/")[-1]
            image_name_path= os.path.abspath(os.getcwd())+"/" + image_name
            self.step.genStep("Upgrading Azure Ecorg VM image to %s" % image_name)
            logger.info(image_name_path)
            cmd="scp -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no -i %s %s admin@%s:/var/opt/tms/images/" % (self.sqa1_key, image_name_path, app_ip)
            logger.info(cmd)
            out=os.system(cmd)
            logger.info(out)
            if "lost connection" in out:
                raise Exception("scp image to appliance failed")
            resp = self.spsessions[0].execute(("image install scp://admin:<set-appliance-admin-password>@" + lab_credentials.get('ip_2727') + "/var/opt/tms/images/") + image_name)
            logger.info(str(resp))
            count = 0
            while count < wait_time:
                resp = self.spsessions[0].execute("show image status")
                logger.info(str(resp))
                if "The image file is not found" in resp or "FAIL:" in resp:
                    logger.info("Unable to find image file at url: " + image_name)
                    break
                if "Installed the boot image successfully" in resp:
                    time.sleep(10)
                    self.step.genInfo("Image upgradation successful.")
                    self.step.genInfo("Rebooting the appliance.")
                    self.spsessions[0].execute("boot system next")
                    self.spsessions[0].execute("write memory")
                    self.spsessions[0].execute_async('reboot')
                    time.sleep(300)
                    os.system("rm "+image_name_path)
                    return True
                else:
                    self.step.genInfo("Waiting for the message 'Installed the boot image successfully'")
                    time.sleep(sleep_time)
                    count = count + sleep_time
            logger.info("Upgrade failed for Azure Ecorg VM image to %s" % image_url)
            return False

        def download_vm_image(self, image_url=None):
            if image_url is None:
                branch = os.environ['VXOA_BRANCH']
                latest_build = New_appliancehelper.getLatestImageVersion(branch)
                image_url = ("http://" + lab_credentials.get('ip_2170') + "/builds/latest/image-") + latest_build + ".img"
            self.step.genStep("Downloading build image from %s" % image_url)
            image_name = image_url.split("/")[-1]
            print((os.getcwd()))
            print((os.path.abspath(os.getcwd())))
            os.system("curl %s -o %s" % (image_url, image_name))
            self.step.genInfo("Build image downloaded")
            return image_url