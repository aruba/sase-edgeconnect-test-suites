import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
import sys

class systemVxoaRadiusSnoopingCFDTemp(SystemVxoaTemp):
    """
    TE-1191:    Tunneld hangs and crashes while snooping RADIUS packets with improper attribute length values
            VXOA-69531 Appliance rebooted due to process tunneld in non-responsive <redacted-ip>_94654
            Setup file for testcases automation scripts.
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.version_check_for_fix()
        self.init()

    def version_check_for_fix(self):
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sp_version = getApplianceVersion(self.spsessions[0], 'first_3d_int')
        self.vxoa_beyond9280 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0417')))
        self.vxoa_beyond9330 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0424')))
        self.vxoa_beyond9410 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0430')))
        self.vxoa_beyond9500 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0439')))
        if self.vxoa_beyond9280 or self.vxoa_beyond9330 or self.vxoa_beyond9410 or self.vxoa_beyond9500:
            self.step.genStep("Starting to test the CFD as fix is available and version is %s" %self.sp_version)
        else:
            self.step.genStep("CFD fix not available for this release, exiting. Version details : Current %s Expected >= 928|933|941|950" % self.sp_version)
            sys.exit(0)

    def enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet": {"self": True, "vrf": {"0": {"add_local_lan": True, "add_local_wan": True}}}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def enableRadiusSnooping0nAppliance(self,sess):
        # if sess == "":
        #     sess=self.spsessions[0]
        self.step.genStep("Enabling  radius snooping on dut appliances")
        sess.execute("user-profile radius-snooping enable")
        time.sleep(10)
        sess.execute("wr me")
        time.sleep(5)

    def take_user_profile_template_file_bkp(self, sess,restore=False):
        applianceCliToShell(sess)
        if restore == True:
            self.step.genStep("restore /var/opt/tms/user_profile/bkp_template to /var/opt/tms/user_profile/template on appliance")
            sess.execute("cd /var/opt/tms/user_profile")
            res = sess.execute("ls -lrt")
            self.step.genInfo(res)
            sess.execute("mv bkp_template template")
            sess.execute("rm -rf template~")
            res1 = sess.execute("ls -lrt")
            self.step.genInfo(res1)
        else:
            self.step.genStep("move /var/opt/tms/user_profile/template to /var/opt/tms/user_profile/bkp_template on appliance")
            sess.execute("cd /var/opt/tms/user_profile")
            res = sess.execute("ls -lrt")
            self.step.genInfo(res)
            sess.execute("mv template bkp_template")
            sess.execute("rm -rf template~")
            res1 = sess.execute("ls -lrt")
            self.step.genInfo(res1)
        applianceShellToCli(sess)

    def copy_files(self, file, username, password, server_ip, dst_path):
        scp_cmd = 'sshpass -p %s scp -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no ' % password
        self.step.genInfo('Copying file %s to host %s !' % (file.split("/")[-1], server_ip))
        count = 0
        while count <= 2:
            res = os.system(scp_cmd + '%s  %s@%s:%s' % (file, username, server_ip, dst_path))
            # res = os.system(scp_cmd + os.path.dirname(os.path.abspath(__file__)) + '/%s  %s@%s:%s' % (
            # file, username, server_ip, dst_path))
            if not res:
                self.step.genInfo('Copying file %s to host %s done!' % (file.split("/")[-1], server_ip))
                return 1
            else:
                self.step.genWarning(
                    "ERROR: File %s could not be copied to host %s | Iteration %s " % (file.split("/")[-1], server_ip, count))
                time.sleep(2)
                count += 1

    def config_instrumented_ip_on_tgs(self, sess, ip):
        # " ip route add <redacted-ip>/24 via <redacted-ip>"
        count = 0
        while count <= 2:
            self.step.genInfo("ifconfig eth1 %s/24" % ip)
            res = sess['tgsess'].execute("ifconfig eth1 %s/24" % ip)
            if not res:
                self.step.genInfo('IP config on eth1 done on TG - %s' % sess['name'])
                return 1
            else:
                self.step.genWarning("ERROR: configuring IP on eth1  on TG - %s| Iteration %s " % (sess['name'], count))
                time.sleep(2)
                count += 1

    def config_route_to_instrumented_ip_on_tgs(self, sess, ip, gw):
        # " ip route add <redacted-ip>/24 via <redacted-ip>"
        count = 0
        while count <= 2:
            self.step.genInfo("ip route add %s via %s" % (ip, gw))
            res = sess['tgsess'].execute("ip route add %s via %s" % (ip, gw))
            if not res:
                self.step.genInfo('IP route config  done on TG - %s' % sess['name'])
                return 1
            else:
                self.step.genWarning("ERROR: configuring  IP route  on TG - %s| Iteration %s " % (sess['name'], count))
                time.sleep(2)
                count += 1

    def update_lan0_ip(self, sp, ip):
        dep_profile = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        for item in dep_profile['modeIfs']:
            if item['ifName'] == 'lan0':
                self.step.genInfo("hi")
                item['applianceIPs'][0]['ip'] = ip
                break
        appliancePostBySp(RestURL.DEPLOYMENT, dep_profile, sp)
        self.step.genInfo("Deployment profile updated for %s" % str(sp['name']))

    def tunbug_cmd_verify(self):
        sess = self.spsessions[0]
        self.step.genStep("Executing -- tunbug gu4 --- command on Apppliance vxa")
        response = sess.execute("tunbug gu4")
        self.step.genInfo(response)
        lines = response.splitlines()
        for line in lines:
            if "User MAC" in line:
                fields_key = line.split("|")
            elif "|" in line:
                fields_value = line.split("|")
        self.beyond9420 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0431')))
        if not self.beyond9420:
            del fields_value[1]
        res = dict(map(lambda i, j: (i, j), fields_key, fields_value))
        return res

    def start_radius_server_utility(self, sess):
        self.step.genInfo("execute - cd %s" % self.destination_path[0])
        sess['tgsess'].execute("cd %s" % self.destination_path[0])
        self.step.genInfo("execute -  ./%s &" % self.filenames[0])
        res = sess['tgsess'].execute("./%s &" % self.filenames[0])
        self.step.genInfo(res)
        pid = res.split(" ")[1]
        if pid:
            self.step.genInfo('Server started successfully on TG - %s' % sess['name'])
            return 1
        else:
            self.step.genWarning("ERROR: starting radius server on TG - %s " % sess['name'])

    def start_radius_client_utility(self, sess, utility):
        '''
message sent
251 bytes recvd
message sent
        '''
        self.step.genInfo("execute - cd %s" % self.destination_path[0])
        sess['tgsess'].execute("cd %s" % self.destination_path[0])
        self.step.genInfo("execute -  ./%s" % utility)
        res = sess['tgsess'].execute("./%s" % utility, timeout=30)
        self.step.genInfo(res)
        if "message sent" in res and "bytes recvd" in res:
            self.step.genInfo('Client started successfully on TG - %s' % sess['name'])
            return 1
        else:
            self.step.genWarning("ERROR: starting Client  on TG - %s" % sess['name'])

    def verify_var_log_files(self, sess):
        self.step.genStep("Verify /var/log/messages for SIGQUIT/CRITICAL log on appliance")
        applianceCliToShell(sess)
        for i in range(0, 11):
            self.step.genInfo("checking log for the iteration no : %s[out of 10] * 60 seconds elapsed" % i)
            response = sess.execute("cat /var/log/messages | grep -i crit")
            self.step.genInfo(response)
            '''
            tail -f -s 60 -n +0  /var/log/messages  | grep  -m 1 -i crit
            Tail the entire file by starting on line zero (-n +0), poll it every -s seconds, and grep stops after -m matches.
            '''
            for log_msg in self.log_patterns:
                self.step.genInfo("check if log msg --- \n%s\n --- is present in grep output of messages or not"%log_msg)
                assert_false(log_msg in response, "tunneld is hung and process is restarting CFD | VXOA-69531 issue is hit || here is the log msg - %s"%log_msg)
            time.sleep(60)
        applianceShellToCli(sess)

    def rebootAppliance(self, sess):
        self.step.genStep("Reboot appliance")
        sess.execute('wr m')
        sess.execute('reboot')
        time.sleep(5)
        self.step.genStep("Waiting for appliances to reboot")
        session.waitForAppliancesToReboot([sess])
        self.step.genStep("Wait 45 seconds to reboot %s" % sess.session['name'])
        time.sleep(45)
        self.step.genStep("Regain appliance %s session" % sess.session['name'])
        sess.close()
        sess = ApplianceSession(self.sps[0])

    def restore_tgs(self, sess):
        # " ip route add <redacted-ip>/24 via <redacted-ip>"

        self.step.genInfo("cd /root/Downloads")
        sess['tgsess'].execute("cd /root/Downloads")
        for files in self.filenames:
            self.step.genInfo("rm -rf %s" %files)
            sess['tgsess'].execute("rm -rf %s" %files)
        self.step.genInfo("service network restart")
        res = sess['tgsess'].execute("service network restart")
        self.step.genInfo(res)
        if 'OK' in res:
            self.step.genInfo(' TG restored- %s' % sess['name'])
            return 1
        else:
            self.step.genWarning("ERROR:  TG not restored - %s " % (sess['name']))
            time.sleep(2)

    def stop_radius_server_utility(self, sess):
        self.step.genInfo("ps -aef | grep -i %s" %self.filenames[0])
        result = sess['tgsess'].execute("ps -aef | grep -i %s" %self.filenames[0])
        self.step.genInfo(result)
        for line in result.splitlines():
            if "grep" not in line and self.filenames[0] in line :
                res2 = [x for x in line.split(" ") if x != ""]
                self.step.genInfo("The pid of radius server is %s " %res2[1])
                res3 = sess['tgsess'].execute("kill -9 %s" %res2[1])
                if "No such process" in res3:
                    self.step.genWarning("ERROR:  radius server kill failed - %s" % (sess['name']))
                    return 1
                else:
                    self.step.genInfo(' radius server killed successfully - %s' % sess['name'])
                break

    def stop_radius_client_utility(self, sess):
        for file in self.filenames(1,4):
            self.step.genInfo("ps -aef | grep -i %s" % file)
            result = sess['tgsess'].execute("ps -aef | grep -i %s" % file)
            self.step.genInfo(result)
            for line in result.splitlines():
                if "grep" not in line and file in line:
                    res2 = [x for x in line.split(" ") if x != ""]
                    self.step.genInfo("The pid of radius server is %s " % res2[1])
                    res3 = sess['tgsess'].execute("kill -9 %s" % res2[1])
                    if "No such process" in res3:
                        self.step.genWarning("ERROR:  radius client kill failed - %s" % (sess['name']))
                        return 1
                    else:
                        self.step.genInfo(' radius client killed successfully - %s' % sess['name'])
                    break

    def tearDown(self):
        try:
            self.step.genInfo("I do nothing in Temp  teardown please run cleanup suite to clean the mess")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
