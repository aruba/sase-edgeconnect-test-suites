from .report import TabReport
import time, logging, os
from api.common.globals import GmsTestGlobals
from api.common.utils import getImages
from selenium.common.exceptions import StaleElementReferenceException
import session

logger=logging.getLogger(__name__)

class UpgradeAppliances(TabReport):
    """
    Load alarm tab from UI
    """
    def __init__(self):
        super(UpgradeAppliances, self).__init__()
        self.el = self.be.el['gms_upgrade_appliance_software']
        self.tb = self.tb(table=self.el['section vxoa_image_table'], index=self.el['table img_name'])
        self.app_tb = self.tb(table=self.el['section target_app_table'],index=self.el['table app_appliance'])

    def wait_for_upgrading(self, completion_status_text,time_out=10, checktimes=30):
        n = 1
        while True:
            time.sleep(time_out)
            try:
                app_table = self.app_tb.data()
                for app in app_table:
                    logger.info("%s status: %s" % (app[0],app[2]))
                if completion_status_text.lower() == 'success':
                    if len(app_table) == len([x for x in app_table if completion_status_text in x[1] or 'version did not change' in x[1]]):
                        return True
                else:
                    if len(app_table) == len([x for x in app_table if completion_status_text in x[1]]):
                        return True
            except StaleElementReferenceException:
                continue
            finally:
                logger.info("Upgrading has token %d seconds" % (n*time_out))
                n += 1
                if n > checktimes:
                    logger.error("Upgrading took too long time: %d seconds" % (n*time_out))
                    return False
    
    def get_latest_image(self, current=[], vxoa_branch=None):
        if vxoa_branch is None:
            if "VXOA_BRANCH" in os.environ:
                vxoa_branch = os.environ["VXOA_BRANCH"]
            else:
                vxoa_branch = "0.0.0.0";
        builds = getImages(branch=vxoa_branch, num=5)
        latest_build = [x for x in builds if x not in current][0]
        latest_file = "image-" + latest_build + ".img"
        logger.info("The lastest appliance image: %s" % latest_file)
        gms = GmsTestGlobals.getGMSHost()
        gms_session = session.Gms_Shell(gms)
        gms_session.execute('cd /home/gms/gms/ftp/images')
        cmd = "wget http://mi3/builds/latest/{0} -O {0}".format(latest_file)
        gms_session.execute_async(cmd)
        logger.info("Start downloading image")
        for i in range(120):
            logger.info("Sleeping for 1 second")
            time.sleep(1)
            res = gms_session.execute_completed()
            if res:
                logger.info("Done")
                break
        gms_session.close()
        return latest_build
