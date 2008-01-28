from PyQt4 import QtCore, QtGui
from ConfigDialogBase import Ui_ConfigDialog

class ConfigDialog(QtGui.QDialog, Ui_ConfigDialog):
  def __init__(self, parent):
    QtGui.QDialog.__init__(self, parent)
    self.setupUi(self)
