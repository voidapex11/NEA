use crate::constants;
use crate::compute::is_oob;
use pyo3::prelude::*;
use std::cell::RefCell;
use std::rc::Rc;

#[derive(FromPyObject, Debug)]
pub struct Wall {
        x: i32,
        y: i32,
}

pub fn walls_to_mask(
        walls: Vec<Wall>,
) -> [[bool; constants::DIMENTIONS[0] as usize];
           constants::DIMENTIONS[1] as usize] {
        let mut output = Rc::new(RefCell::new(
                [[false; constants::DIMENTIONS[0] as usize];
                        constants::DIMENTIONS[1] as usize],
        ));
        walls.iter()
        .filter(|wall| {
                !is_oob(wall.x.into(), wall.y.into())
        })
        .for_each(|wall| {
                (*output.borrow_mut())[wall.x as usize]
                        [wall.y as usize] = true
        });
        <RefCell<
                [[bool; constants::DIMENTIONS[0] as usize];
                        constants::DIMENTIONS[1] as usize],
        > as Clone>::clone(&*output)
        .into_inner()
}
