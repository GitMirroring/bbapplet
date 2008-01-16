#!/usr/bin/env python
import sys, re
from PyQt4 import QtCore, QtGui

from threading import Thread

from twisted.spread import pb
from twisted.cred import credentials, error
from twisted.internet import reactor

class StatusAction(pb.Referenceable):
  def __init__(self, events):
    self.builders = {}
    self.events = events

  def connected(self, remote):
    print "connected"
    self.remote = remote
    remote.callRemote("subscribe", self.events, 5, self)

  def remote_builderAdded(self, buildername, builder):
    print "builderAdded", buildername

  def remote_builderRemoved(self, buildername):
    print "builderRemoved", buildername

  def remote_builderChangedState(self, buildername, state, eta):
    print "builderChangedState", buildername, state, eta

  def remote_buildStarted(self, buildername, build):
    print "buildStarted", buildername

  def remote_buildFinished(self, buildername, build, results):
    print "buildFinished", results

  def remote_buildETAUpdate(self, buildername, build, eta):
    print "ETA", buildername, eta

  def remote_stepStarted(self, buildername, build, stepname, step):
    print "stepStarted", buildername, stepname

  def remote_stepFinished(self, buildername, build, stepname, step, results):
    print "stepFinished", buildername, stepname, results

  def remote_stepETAUpdate(self, buildername, build, stepname, step, eta, expectations):
    print "stepETA", buildername, stepname, eta

  def remote_logStarted(self, buildername, build, stepname, step, logname, log):
    print "logStarted", buildername, stepname

  def remote_logFinished(self, buildername, build, stepname, step, logname, log):
    print "logFinished", buildername, stepname

  def remote_logChunk(self, buildername, build, stepname, step, logname, log, channel, text):
    ChunkTypes = ["STDOUT", "STDERR", "HEADER"]
    print "logChunk[%s]: %s" % (ChunkTypes[channel], text)


class Client(Thread):
  def __init__(self, master, events="steps"):
    Thread.__init__(self)
    self.master = master
    self.listener = StatusAction(events)
    
  def run(self):
    self.startConnecting()
    reactor.run(installSignalHandlers=0)

  def startConnecting(self):
    try:
      host, port = re.search(r'(.+):(\d+)', self.master).groups()
      port = int(port)
    except:
      print "unparseable master location '%s'" % self.master
      print " expecting something more like localhost:8007"
      raise
    cf = pb.PBClientFactory()
    creds = credentials.UsernamePassword("user", "passwd")
    d = cf.login(creds)
    reactor.connectTCP(host, port, cf)
    d.addCallbacks(self.connected, self.not_connected)
    return d

  def connected(self, ref):
    ref.notifyOnDisconnect(self.disconnected)
    self.listener.connected(ref)

  def not_connected(self, why):
    if why.check(error.UnauthorizedLogin):
      print """Unable to login.. are you sure we are connecting to a
buildbot.status.client.PBListener port and not to the slaveport?"""
    reactor.stop()
    return why

  def disconnected(self, ref):
    print "lost connection"
        # we can get here in one of two ways: the buildmaster has
        # disconnected us (probably because it shut itself down), or because
        # we've been SIGINT'ed. In the latter case, our reactor is already
        # shut down, but we have no easy way of detecting that. So protect
        # our attempt to shut down the reactor.
    try:
      reactor.stop()
    except RuntimeError:
      pass

class BuildbotApplet:
  def __init__(self):
    self.client = Client("buildbot:9881")
    self.client.start()
    if not QtGui.QSystemTrayIcon.isSystemTrayAvailable():
      print "Non system tray available"
      sys.exit(1)
      
    self.trayIcon = QtGui.QSystemTrayIcon()
    self.trayIcon.setIcon(QtGui.QIcon("ok.png"))
    self.trayIcon.show()


if __name__ == '__main__':
  app = QtGui.QApplication(sys.argv)
  applet = BuildbotApplet()
  sys.exit(app.exec_())

