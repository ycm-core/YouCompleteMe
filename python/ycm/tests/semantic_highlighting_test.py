# Copyright (C) 2026 YouCompleteMe contributors
#
# This file is part of YouCompleteMe.
#
# YouCompleteMe is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# YouCompleteMe is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with YouCompleteMe.  If not, see <http://www.gnu.org/licenses/>.

from ycm.tests.test_utils import MockVimModule
vim = MockVimModule()

from hamcrest import assert_that, calling, equal_to, raises
from unittest import TestCase
from unittest.mock import patch

from ycm import semantic_highlighting as sh


def Token( line, start, end, token_type = 'variable' ):
  return {
    'type': token_type,
    'range': {
      'start': { 'line_num': line, 'column_num': start },
      'end': { 'line_num': line, 'column_num': end },
    },
  }


def Highlighter( tokens ):
  highlighter = sh.SemanticHighlighting( 1 )
  highlighter._latest_response = { 'tokens': tokens }
  return highlighter


class SemanticHighlightingTest( TestCase ):
  @patch( 'ycm.text_properties.ClearTextProperties' )
  @patch( 'ycm.text_properties.AddTextProperty' )
  def test_Draw_SkipsStaleTokens( self, add_prop, clear_props ):
    # The buffer changed since the tokens were requested, so some are beyond
    # the end of their line or of the buffer
    add_prop.side_effect = [
      None,
      vim.error( 'E964: Invalid column number: 99' ),
      vim.error( 'E966: Invalid line number: 99' ),
      None,
    ]
    highlighter = Highlighter( [ Token( 1, 1, 4 ),
                                 Token( 1, 99, 102 ),
                                 Token( 99, 1, 4 ),
                                 Token( 2, 1, 4 ) ] )
    highlighter._Draw()

    assert_that( add_prop.call_count, equal_to( 4 ) )
    clear_props.assert_called_once()


  @patch( 'ycm.text_properties.ClearTextProperties' )
  @patch( 'ycm.text_properties.AddTextProperty',
          side_effect = vim.error( 'E123: Some other error' ) )
  def test_Draw_OtherErrorsRaise( self, *args ):
    highlighter = Highlighter( [ Token( 1, 1, 4 ) ] )
    assert_that( calling( highlighter._Draw ), raises( vim.error, 'E123' ) )


  def test_GrowRangeIfNeeded_NothingRequested( self ):
    # e.g. a response is drawn after the request for an invisible buffer
    highlighter = sh.SemanticHighlighting( 1 )
    highlighter.GrowRangeIfNeeded( Token( 1, 1, 4 )[ 'range' ] )
