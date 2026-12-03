from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp

class SystemVxoaTE852VXOA57508CFDTemp(SystemVxoaTemp, unittest.TestCase):
    """
    This is a template for CFD TE-852 VXOA-57508 scripts
    author: rbaranwal
    """

    def init(self):
        pass

    def setUp(self):
        self.base_init()
        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def get_proc_max_snapshots(self, sp, proc):
        cmd = "show pm process %s" % proc
        output = self.spsession[sp['name']].execute(cmd)
        lines = output.split("\r\n")
        snapshot_count = ""
        for line in lines:
            if 'Max snapshots:' in line:
                snapshot_count = int(re.sub("Max snapshots:\s*", '', line).strip())
                break
        return snapshot_count

    def get_proc_pid(self, sp, process):
        spsession_shell = self.spsession[sp['name']]
        applianceCliToShell(spsession_shell)
        cmd = "ps -aef | grep \'%s\' | grep -v color" % process
        output = spsession_shell.execute(cmd)
        applianceShellToCli(spsession_shell)
        lines = output.split("\r\n")
        for line in lines:
            match = re.match("\S+\s*(\d+)\s*\d+.*/usr/bin/node /opt/tms/lib/web/content/node/app.js.*", line)
            if match:
                proc_pid = match.group(1)
                break
        return proc_pid

    def list_snapshot_files(self, sess, process):
        applianceCliToShell(sess)
        listing_cmd = "ls /var/opt/tms/snapshots/ | grep gz | grep %s" % process
        gzfiles = sess.execute(listing_cmd)
        files = gzfiles.splitlines()
        if 'No such file or directory' in gzfiles or gzfiles.startswith('ls') \
                or len(files) == 0:
            self.step.genInfo(
                'No snapshot files seen on %s' % sess.hostname)
            applianceShellToCli(sess)
            return []
        else:
            self.step.genInfo("Listing all the files in snapshots directory on appliance")
            output = sess.execute('ls -altr /var/opt/tms/snapshots/')
            self.step.genInfo(output)
        applianceShellToCli(sess)
        return files


    def count_snapshot_files(self, sess):
        applianceCliToShell(sess)
        listing_cmd = "ls /var/opt/tms/snapshots/ | grep gz"
        gzfiles = sess.execute(listing_cmd)
        files = gzfiles.splitlines()
        if 'No such file or directory' in gzfiles or gzfiles.startswith('ls') \
                or len(files) == 0:
            self.step.genInfo(
                'No snapshot files seen on %s' % sess.hostname)
            applianceShellToCli(sess)
            return 0
        else:
            self.step.genInfo("Listing all the files in snapshots directory on appliance")
            output = sess.execute('ls -altr /var/opt/tms/snapshots/')
            self.step.genInfo(output)
        applianceShellToCli(sess)
        return len(files)

    def wait_till_staging_dir_is_empty(self, sess, wait_secs=30, loop_count=60):
        applianceCliToShell(sess)
        staging_files = sess.execute('ls /var/opt/tms/snapshots/.staging').strip()
        staging_files_after = []
        if 'No such file or directory' in staging_files or staging_files.startswith('ls') \
                or '_spsshell' in staging_files:
            applianceShellToCli(sess)
            return 1
        else:
            staging_files_after = staging_files.splitlines()
        if len(staging_files_after) > 0:
            self.step.genInfo(
                'Snapshots file is being generated in staging during execution on %s: %s'
                % (sess.hostname, ','.join(staging_files_after)))
            staging_files = sess.execute('ls /var/opt/tms/snapshots/.staging').splitlines()
            loop_times = 0
            while len(staging_files) != 0 and loop_times < loop_count:
                time.sleep(wait_secs)
                staging_files = sess.execute('ls /var/opt/tms/snapshots/.staging').splitlines()
                loop_times += 1
                if loop_times == loop_count:
                    self.step.genWarning("ERROR: Staging directory is not empty after 1800secs")
                    self.step.genWarning(sess.execute('ls /var/opt/tms/snapshots/.staging'))
                    applianceShellToCli(sess)
                    return 0
        applianceShellToCli(sess)
        return 1
