# Copyright 2021 AIPlan4EU project
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
"""
This module defines an Object of a planning problem.
An Object is represented by a name and by its type.
"""

from typing import Optional
from tp_mcts_cpp.vendor_model.environment import Environment, get_environment
import tp_mcts_cpp.vendor_model.model.types

class Object:
    """
    Represents an `Object` of the `tp_mcts_cpp.vendor_model` library.

    An `Object` contains 2 parts:
    - `name`: a string containing the `Object's` :func:`name <tp_mcts_cpp.vendor_model.model.Object.name>`.
    - `type`: a :class:`~tp_mcts_cpp.vendor_model.model.Type` representing the planning :func:`user_type <tp_mcts_cpp.vendor_model.model.Object.type>` associated to this `Object`.

    The `Object` class is immutable.
    """

    def __init__(
        self,
        name: str,
        typename: "tp_mcts_cpp.vendor_model.model.types.Type",
        environment: Optional[Environment] = None,
    ):
        self._name = name
        self._typename = typename
        self._env = get_environment(environment)
        assert self._env.type_manager.has_type(
            typename
        ), "type of the object does not belong to the same environment of the object"

    def __repr__(self) -> str:
        return self.name

    def __eq__(self, oth: object) -> bool:
        if isinstance(oth, Object):
            return (
                self._name == oth._name
                and self._typename == oth._typename
                and self._env == oth._env
            )
        else:
            return False

    def __hash__(self) -> int:
        return hash(self._name) + hash(self._typename)

    @property
    def name(self) -> str:
        """Returns the `Object` `name`."""
        return self._name

    @property
    def type(self) -> "tp_mcts_cpp.vendor_model.model.types.Type":
        """Returns the `Object` `Type`."""
        return self._typename

    @property
    def environment(self) -> "Environment":
        """Return the `Object` `Environment`"""
        return self._env

    #
    # Infix operators
    #

    def Equals(self, right):
        return self._env.expression_manager.Equals(self, right)
