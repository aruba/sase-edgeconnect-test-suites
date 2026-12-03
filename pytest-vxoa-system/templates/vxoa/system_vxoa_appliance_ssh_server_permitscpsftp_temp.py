from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

class SystemVxoaApplianceSshServerPermitscpsftpTemp(object):

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # VXs
        self.sp_name = ['autovrfhp-ecva']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs_name = ['autovrfhp-tga1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        # vxa wan0
        self.spa_wan0 = self.tb_para['ecva-wan0-ip']
        # vxa lan0
        self.spa_lan0 = self.tb_para['ecva-lan0-ip']
        self.gmsrest = GmsRest()
        #
        self.all_segments = self.drive_data['all_segments']
        self.base_vrfs = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                          "Default", "Default"]
        self.base_zones = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                           "Default", "Default"]
        self.all_segments = self.drive_data['all_segments']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.default_list = ["Default", "Default"]
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.appA_lan_ifaces = self.drive_data['appA_lan_interfaces']
        self.dep_vrfs = self.drive_data['dep_vrfs']
        self.dep_zones = self.drive_data['dep_zones']
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.regions = self.drive_data['regions']
        self.fw_zones = self.drive_data['fw_zones']
        #####
        self.init()
        self.sys_mode = [getSystemMode(x) for x in self.spsessions]
        self.tgs[0]['tgsess'].execute("touch test.txt")
        self.tgs[0]['tgsess'].execute("chmod 755 test.txt")
        self.tgs[0]['tgsess'].execute("rm -rf /root/.ssh/id_rsa")
        self.tgs[0]['tgsess'].execute("rm -rf /root/.ssh/id_rsa.pub")
        self.tgs[0]['tgsess'].execute("rm -rf /root/.ssh/known_hosts")
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("rm -rf .ssh")
        self.spsessions[0].execute("rm -rf test.txt")
        applianceShellToCli(self.spsessions[0])
        json_data = applianceGet(RestURL.MANAGEMENT_SERVICES)
        logger.info("json_data: %s " % json_data)
        assert_true(json_data["sshd"]["srcinf"] == 'any', "Appliance Management service sshd check to set as any")

        # vxoa version
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        self.beyond910 = compareApplianceVersion(self.spsessions[0], "9.1.0")

    def configSubnetSharing(self, status='enable'):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Enable 'Use shared subnet information' on %s" % self.sp_name[num])
            configSubnetsSharing(sess, status)
            configLocalSubnetsSharing(sess, status)

    def verifySshServerConfig(self, ssh_server='yes', permitscpsftp='no'):
        self.step.genStep("Verify SSH server and Permitscpsftp status")
        output = self.spsessions[0].execute("show ssh server")
        for line in output.splitlines():
            if (re.search(r'SSH server enabled:', line)):
                match = re.findall("SSH server enabled: +([a-z]+)", line)
                assert_equal(ssh_server, match[0], "SSH server status Correctly configured")
            if (re.search(r'SSH server Permitscpsftp:', line)):
                match = re.findall("SSH server Permitscpsftp: +([a-z]+)", line)
                assert_equal(permitscpsftp, match[0],"SSH server Permitscpsftp configured")

    def tryscpsftpaccess(self, user, password, host, path, file, type='scp', expected_sucess=True, with_keys=False):
        """
        copy files to remote server or to local.
        user: ssh user name
        password: password of the user
        host: ip address of the remote server
        path: The path in remote where the files copy to or from.
        files: list of files to be copied or single file.
        """
        if (type == 'sftp'):
            if (with_keys):
                if (expected_sucess):
                    logger.info('sftp -o StrictHostKeyChecking=no %s@%s' % (user, host))
                    self.tgs[0]['tgsess'].sendline('sftp -o StrictHostKeyChecking=no %s@%s' % (user, host))
                else:
                    logger.info('sftp -o StrictHostKeyChecking=no %s@%s' % (user, host))
                    data = self.tgs[0]['tgsess'].execute('sftp -o StrictHostKeyChecking=no %s@%s' % (user, host))
                    return data
            else:
                logger.info('sftp -o StrictHostKeyChecking=no %s@%s' % (user, host))
                self.tgs[0]['tgsess'].sendline('sftp -o StrictHostKeyChecking=no %s@%s' % (user, host))
        else:
            if (with_keys):
                logger.info('scp -o StrictHostKeyChecking=no %s %s@%s:%s' % (file, user, host, path))
                data = self.tgs[0]['tgsess'].execute('scp -o StrictHostKeyChecking=no %s %s@%s:%s' % (file, user, host, path))
            else:
                logger.info(
                    'sshpass -p %s scp -o StrictHostKeyChecking=no %s %s@%s:%s' % (password, file, user, host, path))
                data = self.tgs[0]['tgsess'].execute(
                    'sshpass -p %s scp -o StrictHostKeyChecking=no %s %s@%s:%s' % (password, file, user, host, path))
            return data
        time.sleep(5)
        if (with_keys):
            if (type == 'sftp'):
                if (expected_sucess):
                    self.tgs[0]['tgsess'].PROMPT = r"sftp>"
                    self.tgs[0]['tgsess'].prompt()
                    self.tgs[0]['tgsess'].sendline("put %s %s" % (file, file))
                    time.sleep(5)
                    self.tgs[0]['tgsess'].prompt()
                else:
                    self.tgs[0]['tgsess'].PROMPT = r"#"
                    self.tgs[0]['tgsess'].prompt()
                    self.tgs[0]['tgsess'].sendline()
                    self.tgs[0]['tgsess'].PROMPT = r"#"
                    self.tgs[0]['tgsess'].prompt()
            data = self.tgs[0]['tgsess'].before
            return data
        self.tgs[0]['tgsess'].PROMPT = r"Password: "
        time.sleep(2)
        self.tgs[0]['tgsess'].prompt()
        self.tgs[0]['tgsess'].sendline(password)
        time.sleep(5)
        self.tgs[0]['tgsess'].sendline()
        time.sleep(5)
        if (type == 'sftp'):
            if (expected_sucess):
                self.tgs[0]['tgsess'].PROMPT = r"sftp>"
                self.tgs[0]['tgsess'].prompt()
                self.tgs[0]['tgsess'].sendline("put %s %s" % (file, file))
                time.sleep(5)
                self.tgs[0]['tgsess'].prompt()
                self.tgs[0]['tgsess'].sendline('exit')
                self.tgs[0]['tgsess'].PROMPT = r"#"
                self.tgs[0]['tgsess'].prompt()
            else:
                self.tgs[0]['tgsess'].sendline()
                self.tgs[0]['tgsess'].PROMPT = r"#"
                self.tgs[0]['tgsess'].prompt()
        data = self.tgs[0]['tgsess'].before
        return data

    def generatekey(self):
        self.tgs[0]['tgsess'].execute("rm -rf /root/.ssh/id_rsa")
        self.tgs[0]['tgsess'].execute("rm -rf /root/.ssh/id_rsa.pub")
        self.tgs[0]['tgsess'].execute("rm -rf /root/.ssh/known_hosts")
        self.tgs[0]['tgsess'].sendline("ssh-keygen -t rsa -b 4096")
        time.sleep(5)
        self.tgs[0]['tgsess'].PROMPT = r":"
        self.tgs[0]['tgsess'].prompt()
        self.tgs[0]['tgsess'].sendline()
        time.sleep(2)
        self.tgs[0]['tgsess'].prompt()
        self.tgs[0]['tgsess'].sendline()
        time.sleep(2)
        self.tgs[0]['tgsess'].prompt()
        self.tgs[0]['tgsess'].sendline()
        time.sleep(2)
        self.tgs[0]['tgsess'].PROMPT = r"#"
        self.tgs[0]['tgsess'].prompt()
        data = self.tgs[0]['tgsess'].before
        assert_true("Your public key has been saved in /root/.ssh/id_rsa.pub" in data, "Key has been generated")
        logger.info(data)

    def systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
            sess.execute("write memory")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def systemVxoaApplianceSshServerPermitscpsftpTemp(self):
        pass

    def tearDown(self):
        pass
