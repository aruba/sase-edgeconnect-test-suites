import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import os

pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.systemtest_vxoa_aaa_mini,
    pytest.mark.administration_user_management,
    pytest.mark.test_00_aaa_auth_setup
]
class Test00AaaAuthSetup(SystemVxoaUserAuthAAATemp, TestCase):
    """
    Setup for AAA Auth testcases.
    author: lab_user
    """

    def test_00_aaa_auth_setup(self):
        logging.info("It is pre-requisite that Radius and TACACS+ are installed on TGs (tga and tgb) and Wanems (wanem1 and wanem2)")
        path = os.path.dirname(sys.modules[self.__class__.__module__].__file__)
        root_password = lab_credentials.get('root_password')
        devices = ["tga", "tgb", "wanem1", "wanem2"]
        mgmt_addrs = [self.tga_mgmt_addr, self.tgb_mgmt_addr, self.wanem_mgmt_addr, self.wanem2_mgmt_addr]
        sessions = [self.tga, self.tgb, self.wanemsession, self.wanemsession2]
        for device, mgmt_addr in zip(devices, mgmt_addrs):
            from_file = "%s/%s_raddb_clients.conf" % (path, device)
            to_file = "/etc/raddb/clients.conf"
            self.step.genStep("Copy file %s to %s as %s" % (from_file, device, to_file))
            cmd1 = "sshpass -p %s scp -r %s root@%s:%s" % (root_password, from_file, mgmt_addr, to_file)
            exit_status1 = os.system(cmd1)
            if exit_status1:     # Non-zero exit status means copying has failed
                logger.error("Copying file %s to %s as %s failed" % (from_file, device, to_file))
                logger.error("Exit code: %s" % os.WEXITSTATUS(exit_status1))
                sys.exit(1)
            from_file = "%s/%s_raddb_users" % (path, device)
            to_file = "/etc/raddb/users"
            self.step.genStep("Copy file %s to %s as %s" % (from_file, device, to_file))
            cmd2 = "sshpass -p %s scp -r %s root@%s:%s" % (root_password, from_file, mgmt_addr, to_file)
            exit_status2 = os.system(cmd2)
            if exit_status2:     # Non-zero exit status means copying has failed
                logger.error("Copying file %s to %s as %s failed" % (from_file, device, to_file))
                logger.error("Exit code: %s" % os.WEXITSTATUS(exit_status2))
                sys.exit(1)
            from_file = "%s/%s_raddb_sites_available_default" % (path, device)
            to_file = "/etc/raddb/sites-available/default"
            self.step.genStep("Copy file %s to %s as %s" % (from_file, device, to_file))
            cmd3 = "sshpass -p %s scp -r %s root@%s:%s" % (root_password, from_file, mgmt_addr, to_file)
            exit_status3 = os.system(cmd3)
            if exit_status3:     # Non-zero exit status means copying has failed
                logger.error("Copying file %s to %s as %s failed" % (from_file, device, to_file))
                logger.error("Exit code: %s" % os.WEXITSTATUS(exit_status3))
                sys.exit(1)
            from_file = "%s/%s_tac_plus.conf" % (path, device)
            to_file = "/etc/tac_plus.conf"
            self.step.genStep("Copy file %s to %s as %s" % (from_file, device, to_file))
            cmd4 = "sshpass -p %s scp -r %s root@%s:%s" % (root_password, from_file, mgmt_addr, to_file)
            exit_status4 = os.system(cmd4)
            if exit_status4:     # Non-zero exit status means copying has failed
                logger.error("Copying file %s to %s as %s failed" % (from_file, device, to_file))
                logger.error("Exit code: %s" % os.WEXITSTATUS(exit_status4))
                sys.exit(1)

        for device, mgmt_addr in zip(devices, mgmt_addrs):
            logging.info("radiusd service on %s could be in failed state with error server.pem: verification failed, following are the workaround steps" % device)
            logging.info("cd /etc/raddb/certs && make destroycerts")
            cmd = "sshpass -p %s ssh root@%s 'cd /etc/raddb/certs && make destroycerts'" % (root_password, mgmt_addr)
            os.system(cmd)
            time.sleep(5)
        logging.info("Waiting for 120 seconds after applying workaround steps above")
        time.sleep(120)
        for device, session in zip(devices, sessions):
            self.step.genStep("Restart radiusd service on %s" % device)
            session.execute("service radiusd restart")
            time.sleep(5)
        logging.info("Waiting for 120 seconds before restarting tac_plus service")
        time.sleep(120)
        for device, session in zip(devices, sessions):
            self.step.genStep("Restart tac_plus service on %s" % device)
            session.execute("service tac_plus restart")
            time.sleep(5)
        logging.info("Waiting for 120 seconds before checking radius and tac_plus service")
        time.sleep(120)
        # For some reason radiusd in wanem2 is in failed state sometimes, workaround is to restart it again 
        #self.wanemsession2.execute("service radiusd restart")
        #time.sleep(10)
        for device, session in zip(devices, sessions):
            self.step.genStep("Check radiusd service status on %s" % device)
            session.execute("service radiusd status")
            time.sleep(5)
            self.step.genStep("Check tac_plus service status on %s" % device)
            session.execute("service tac_plus status")
            time.sleep(5)
        for device, session in zip(devices, sessions):
            self.step.genStep("Check radius ports on %s" % device)
            session.execute("netstat -an | grep '1812\|1813'")
            time.sleep(5)
            self.step.genStep("Check tacacs ports on %s" % device)
            session.execute("netstat -an | grep 49")
            time.sleep(5)
