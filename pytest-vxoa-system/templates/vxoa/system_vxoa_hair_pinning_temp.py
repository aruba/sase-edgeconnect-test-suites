from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

class SystemVxoaHairPinningTemp(object):

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # flows
        self.flowscli = FlowsCli()
        self.init()
        self.sys_mode = [getSystemMode(x) for x in self.spsessions]

        # vxoa version
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

    def configSubnetSharing(self, status='enable'):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Enable 'Use shared subnet information' on %s" % self.sp_name[num])
            configSubnetsSharing(sess, status)
            configLocalSubnetsSharing(sess, status)

    def systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
            sess.execute("write memory")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def removeExistRoutePolicies(self):
        self.step.genStep('Remove original route policies')
        for sp, sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)

    def configTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        time.sleep(20)
        # Create new ones
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active

        for num,sess in enumerate(self.spsessions):
            exp_count = self.tunnels_count[num]
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sp_name[num]))
            count = 0
            for j in range(30):
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - Active")
                count2 = response.count("passThrough_")
                count = count1 - count2
                self.step.genInfo("%s tunnels are created and up/active except passThrough tunnels.." % count)
                if count == exp_count:
                    break
                time.sleep(10)
            assert_equal(count, exp_count)

    def confgiHairPin(self, status='disable'):
        self.step.genStep("%s hair-pinning on all the other appliances" % status.capitalize())
        for num, sess in enumerate(self.spsessions):
            sess.execute("system int-hairpin %s" % status)

    def setHubAppliance(self, sp):
        # remove subnects 0.0.0.0/0 from all the other sps
        self.step.genStep("Remove subnects 0.0.0.0/0 from all the other sps")
        for num, sess in enumerate(self.spsessions):
            sess.execute('no subnet 0.0.0.0/0')
        if sp >= 0:
            # set given sp as hub and advertising 0.0.0.0/0
            self.step.genStep("set %s as hub and advertising 0.0.0.0/0" % self.sp_name[sp])
            if self.beyond821:
                self.spsessions[sp].execute('subnet 0.0.0.0/0')
            else:
                self.spsessions[sp].execute('subnet 0.0.0.0/0 advertize enable')

    def verifyExternalHairpin(self, sp):
        applianceCliToShell(self.spsessions[sp])
        cmd = "tcpdump -i lan0 host %s and host %s -c 4" % (self.dp_ip[0], self.dp_ip[1])
        logs = self.spsessions[sp].execute(cmd)
        time.sleep(15)
        self.spsessions[sp].execute("killall tcpdump")
        self.step.genInfo(logs)
        assert_true(self.dp_ip[0] in logs)
        assert_true(self.dp_ip[1] in logs)
        applianceShellToCli(self.spsessions[sp])

    def systemVxoaHairPinningTemp(self):
        pass

    def tearDown(self):
        pass
